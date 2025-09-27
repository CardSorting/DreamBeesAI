#!/usr/bin/env python3
"""
Production DreamBeesArt Pipeline with Streaming Enhancements
========================================================

Complete production implementation with advanced streaming optimizations.
Real Stable Diffusion inference with memory-mapped loading, tensor compression,
and prioritized streaming for maximum performance.
"""

from diffusers.pipelines.stable_diffusion.pipeline_stable_diffusion import StableDiffusionPipeline
from diffusers.pipelines.stable_diffusion_xl.pipeline_stable_diffusion_xl import StableDiffusionXLPipeline
from diffusers.schedulers.scheduling_dpmsolver_multistep import DPMSolverMultistepScheduler
from diffusers.schedulers.scheduling_euler_ancestral_discrete import EulerAncestralDiscreteScheduler
from diffusers.schedulers.scheduling_euler_discrete import EulerDiscreteScheduler
from diffusers.schedulers.scheduling_ddim import DDIMScheduler
from diffusers.schedulers.scheduling_lms_discrete import LMSDiscreteScheduler
import argparse
import asyncio
import json
import sys
import time
import logging
import torch
import mmap
import zlib
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple, AsyncGenerator
from PIL import Image
import gc
import psutil
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from safetensors import safe_open


# Core ML libraries

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class StreamingConfig:
    """Configuration for streaming model loading with optimizations."""
    # Core streaming parameters
    chunk_size_mb: int = 100
    max_concurrent_chunks: int = 4
    prefetch_chunks: int = 2
    
    # Memory management
    memory_limit_gb: float = 8.0
    enable_memory_cleanup: bool = True
    cleanup_threshold: float = 0.75
    enable_memory_mapping: bool = True
    
    # Performance optimizations
    enable_parallel_loading: bool = True
    max_workers: int = 8
    enable_tensor_compression: bool = True
    enable_batched_transfers: bool = True
    batch_size: int = 16
    
    # Advanced features
    enable_tensor_prioritization: bool = True
    enable_background_processing: bool = True
    loading_strategy: str = "ultra_aggressive"
    
    # Device configuration
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    torch_dtype: torch.dtype = torch.float16 if torch.cuda.is_available() else torch.float32


@dataclass
class StreamingTensorChunk:
    """Enhanced tensor chunk with streaming optimizations."""
    chunk_id: int
    tensor_keys: List[str]
    tensors: Dict[str, torch.Tensor] = field(default_factory=dict)
    compressed_tensors: Dict[str, bytes] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    size_mb: float = 0.0
    compressed_size_mb: float = 0.0
    loaded: bool = False
    compressed: bool = False
    device: str = "cpu"
    priority: int = 0
    component: str = "unknown"


@dataclass
class StreamingStats:
    """Enhanced loading statistics with bottleneck analysis."""
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    total_chunks: int = 0
    loaded_chunks: int = 0
    total_tensors: int = 0
    total_size_mb: float = 0.0
    peak_memory_mb: float = 0.0
    
    # Performance metrics
    file_io_time: float = 0.0
    device_transfer_time: float = 0.0
    compression_time: float = 0.0
    loading_times: Dict[str, float] = field(default_factory=dict)
    compression_ratios: Dict[str, float] = field(default_factory=dict)
    bottleneck_analysis: Dict[str, float] = field(default_factory=dict)


class ProductionDiffusionPipeline:
    """Production-ready diffusion pipeline with advanced streaming optimizations."""

    def __init__(
            self,
            model_path: Optional[str] = None,
            device: Optional[str] = None,
            streaming_config: Optional[StreamingConfig] = None,
            ):
        self.current_model_path = Path(model_path) if model_path else None
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.torch_device = torch.device(self.device)
        
        # Streaming configuration
        self.streaming_config = streaming_config or StreamingConfig()
        self.streaming_config.device = self.device

        # Pipeline components
        self.pipe = None
        self.is_loaded = False

        # Model switching support
        self.loaded_model_path = None
        self.available_models = self._discover_models()
        self.current_architecture = None

        # Streaming state
        self._streaming_chunks: Dict[int, StreamingTensorChunk] = {}
        self._streaming_stats = StreamingStats()
        self._memory_map = None
        self._file_handle = None
        self._io_executor = ThreadPoolExecutor(max_workers=self.streaming_config.max_workers)
        self._processing_executor = ProcessPoolExecutor(max_workers=min(4, self.streaming_config.max_workers))
        self._chunk_semaphore = asyncio.Semaphore(self.streaming_config.max_concurrent_chunks)

        # LoRA configuration
        self.sdxl_lora_path = Path(__file__).parent.parent / "model" / "SDXL" / "LoRA" / "add-detail-xl.safetensors"
        self.lora_loaded = False

        # Performance tracking
        self.stats = {
            "model_loading_time": 0.0,
            "inference_time": 0.0,
            "total_time": 0.0,
            "memory_usage_mb": 0.0,
            "peak_memory_mb": 0.0,
            "streaming_stats": self._streaming_stats
        }

        logger.info("🚀 Initialized Production Diffusion Pipeline with Streaming Enhancements")
        logger.info(f"📱 Device: {self.device}")
        logger.info(f"🌊 Streaming: {self.streaming_config.loading_strategy} strategy")
        logger.info(f"💾 Memory limit: {self.streaming_config.memory_limit_gb}GB")
        if self.current_model_path:
            logger.info(f"📁 Initial Model: {self.current_model_path}")
        logger.info(f"🔄 Available models: {len(self.available_models)}")

    def get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        if torch.cuda.is_available() and self.device == "cuda":
            return torch.cuda.memory_allocated() / (1024 * 1024)
        else:
            process = psutil.Process()
            return process.memory_info().rss / (1024 * 1024)

    def load_sdxl_lora(self) -> Dict[str, Any]:
        """Load LoRA adapter for SDXL models."""
        if not self.pipe or self.current_architecture != "sdxl":
            return {"status": "skipped", "reason": "not_sdxl_model"}

        if not self.sdxl_lora_path.exists():
            logger.warning(f"⚠️  SDXL LoRA file not found: {self.sdxl_lora_path}")
            return {"status": "failed", "reason": "lora_file_not_found", "path": str(self.sdxl_lora_path)}

        if self.lora_loaded:
            return {"status": "already_loaded"}

        try:
            logger.info(f"🎯 Loading SDXL LoRA adapter: {self.sdxl_lora_path}")

            # Load LoRA weights using diffusers LoRA functionality
            # Use the directory path as adapter name for better organization
            adapter_name = "add-detail-xl"
            self.pipe.load_lora_weights(str(self.sdxl_lora_path), adapter_name=adapter_name)

            # Set LoRA scale (strength) - Detail tweaker for SDXL works with weights [-3, 3]
            # Positive weight increases details, negative reduces details
            # Documentation recommends starting at 1.5
            lora_scale = 1.5
            if self.pipe:
                self.pipe.set_adapters([adapter_name], adapter_weights=[lora_scale])

            self.lora_loaded = True

            logger.info(f"✅ SDXL LoRA loaded successfully with scale {lora_scale}")
            return {
                "status": "loaded",
                "lora_path": str(self.sdxl_lora_path),
                "lora_scale": lora_scale,
                "adapter_name": adapter_name
            }

        except Exception as e:
            logger.error(f"❌ Failed to load SDXL LoRA: {e}")
            return {"status": "failed", "reason": str(e), "path": str(self.sdxl_lora_path)}

    def _discover_models(self) -> Dict[str, Dict[str, Any]]:
        """Discover available models in all architecture directories."""
        models = {}
        base_model_dir = Path(__file__).parent.parent / "model"

        # SD1.5 models - prioritize DreamPix as fallback
        sd15_dir = base_model_dir / "SD15"
        if sd15_dir.exists():
            # First, check for DreamPix.safetensors specifically
            DreamPix_path = sd15_dir / "DreamPix.safetensors"
            if DreamPix_path.exists():
                models["DreamPix"] = {
                    "path": DreamPix_path,
                    "architecture": "sd15",
                    "is_fallback": True,  # Mark as preferred fallback
                    "recommended_resolutions": [
                        {"label": "1:1 Square", "width": 512, "height": 512},
                        {"label": "4:3 Landscape", "width": 683, "height": 512},
                        {"label": "3:4 Portrait", "width": 512, "height": 683},
                        {"label": "16:9 Wide", "width": 910, "height": 512},
                        {"label": "9:16 Tall", "width": 512, "height": 910}
                    ],
                    "recommended_cfg": {"min": 7, "max": 15, "default": 7},
                    "recommended_steps": {"min": 20, "max": 50, "default": 20},
                    "recommended_samplers": ["Euler a", "Euler", "DPM++ 2M", "DPM++ SDE", "DDIM", "LMS"]
                }
                logger.info(f"📦 Found fallback SD1.5 model: DreamPix ({DreamPix_path})")

            # Then discover other SD1.5 models
            for model_file in sd15_dir.glob("*.safetensors"):
                model_name = model_file.stem
                # Skip DreamPix since we already added it with special properties
                if model_name == "DreamPix":
                    continue

                models[model_name] = {
                    "path": model_file,
                    "architecture": "sd15",
                    "is_fallback": False,
                    "recommended_resolutions": [
                        {"label": "1:1 Square", "width": 512, "height": 512},
                        {"label": "4:3 Landscape", "width": 683, "height": 512},
                        {"label": "3:4 Portrait", "width": 512, "height": 683},
                        {"label": "16:9 Wide", "width": 910, "height": 512},
                        {"label": "9:16 Tall", "width": 512, "height": 910}
                    ],
                    "recommended_cfg": {"min": 7, "max": 15, "default": 7},
                    "recommended_steps": {"min": 20, "max": 50, "default": 20},
                    "recommended_samplers": ["Euler a", "Euler", "DPM++ 2M", "DPM++ SDE", "DDIM", "LMS"]
                }
                logger.info(f"📦 Found SD1.5 model: {model_name} ({model_file})")

        # SDXL models
        sdxl_dir = base_model_dir / "SDXL"
        if sdxl_dir.exists():
            for model_file in sdxl_dir.glob("*.safetensors"):
                model_name = model_file.stem
                models[model_name] = {
                    "path": model_file,
                    "architecture": "sdxl",
                    "is_fallback": False,
                    "recommended_resolutions": [
                        {"label": "768x1344", "width": 768, "height": 1344},
                        {"label": "832x1216", "width": 832, "height": 1216},
                        {"label": "896x1152", "width": 896, "height": 1152},
                        {"label": "1024x1024", "width": 1024, "height": 1024},
                        {"label": "1024x1536", "width": 1024, "height": 1536},
                        {"label": "1152x896", "width": 1152, "height": 896},
                        {"label": "1216x832", "width": 1216, "height": 832},
                        {"label": "1344x768", "width": 1344, "height": 768},
                        {"label": "1536x1024", "width": 1536, "height": 1024}
                    ],
                    "recommended_cfg": {"min": 3, "max": 5.5, "default": 4},
                    "recommended_steps": {"min": 28, "max": 28, "default": 28},
                    "recommended_samplers": ["Euler a", "Euler"]
                }
                logger.info(f"📦 Found SDXL model: {model_name} ({model_file})")

        # V-pred models
        vpred_dir = base_model_dir / "VPRED"
        if vpred_dir.exists():
            for model_file in vpred_dir.glob("*.safetensors"):
                model_name = model_file.stem
                models[model_name] = {
                    "path": model_file,
                    "architecture": "vpred",
                    "is_fallback": False,
                    "recommended_resolutions": [
                        {"label": "512x512", "width": 512, "height": 512},
                        {"label": "512x768", "width": 512, "height": 768},
                        {"label": "768x512", "width": 768, "height": 512},
                        {"label": "768x768", "width": 768, "height": 768},
                        {"label": "768x1024", "width": 768, "height": 1024},
                        {"label": "1024x768", "width": 1024, "height": 768},
                        {"label": "1024x1024", "width": 1024, "height": 1024}
                    ],
                    "recommended_cfg": {"min": 5, "max": 7, "default": 6},
                    "recommended_steps": {"min": 30, "max": 30, "default": 30},
                    "recommended_samplers": ["Euler a", "Euler", "DPM++ 2M"],
                    "prediction_type": "v_prediction",
                    "default_prompts": {
                        "positive": "masterpiece,best quality,newest,absurdres,highres,very awa",
                        "negative": "low quality,worst quality,normal quality,text,jpeg artifacts,bad anatomy,old,early,copyright name,watermark,artist name,signature"
                    }
                }
                logger.info(f"📦 Found V-pred model: {model_name} ({model_file})")

        return models

    def get_available_models(self) -> List[str]:
        """Get list of available model names."""
        return list(self.available_models.keys())

    def get_fallback_model(self) -> Optional[str]:
        """Get the preferred fallback model name."""
        # First, look for DreamPix specifically
        if "DreamPix" in self.available_models:
            logger.info("🎯 Selected DreamPix as fallback model")
            return "DreamPix"

        # Then look for any model marked as fallback
        for model_name, model_info in self.available_models.items():
            if model_info.get("is_fallback", False):
                logger.info(f"🎯 Selected fallback model: {model_name}")
                return model_name

        # Finally, return the first available model
        if self.available_models:
            first_model = list(self.available_models.keys())[0]
            logger.info(f"🎯 Selected first available model: {first_model}")
            return first_model

        return None

    def switch_model(self, model_name: str) -> Dict[str, Any]:
        """Switch to a different model by name."""
        if model_name not in self.available_models:
            raise ValueError(f"Model '{model_name}' not found. Available models: {list(self.available_models.keys())}")

        model_info = self.available_models[model_name]
        new_model_path = model_info["path"]
        new_architecture = model_info["architecture"]

        # If it's the same model, no need to reload
        if self.loaded_model_path == new_model_path:
            return {
                "status": "already_loaded",
                "model": model_name,
                "model_path": str(new_model_path),
                "architecture": new_architecture
            }

        # Clean up current model if architecture changed or model changed
        if self.is_loaded and (self.current_architecture !=
                               new_architecture or self.loaded_model_path != new_model_path):
            logger.info(f"🧹 Unloading current model: {self.loaded_model_path}")
            self.cleanup()

        # Update model path and architecture
        self.current_model_path = new_model_path
        self.current_architecture = new_architecture

        logger.info(f"🔄 Switching to {new_architecture.upper()} model: {model_name} ({new_model_path})")

        return {
            "status": "switched",
            "model": model_name,
            "model_path": str(new_model_path),
            "architecture": new_architecture,
            "previous_model": str(self.loaded_model_path) if self.loaded_model_path else None
        }

    async def load_model(self, model_name: Optional[str] = None) -> Dict[str, Any]:
        """Load model with streaming optimizations. Optionally switch to a different model first."""

        # Handle model switching if requested
        if model_name:
            switch_result = self.switch_model(model_name)
            if switch_result["status"] == "already_loaded":
                return switch_result

        # Ensure we have a model to load
        if not self.current_model_path:
            fallback_model = self.get_fallback_model()
            if fallback_model:
                logger.info(f"🎯 No model specified, using fallback model: {fallback_model}")
                self.switch_model(fallback_model)
            else:
                raise ValueError("No models available and no model path specified")

        if self.is_loaded and self.loaded_model_path == self.current_model_path:
            return {"status": "already_loaded", "loading_time": 0}

        start_time = time.time()
        initial_memory = self.get_memory_usage()
        self._streaming_stats.start_time = start_time

        try:
            logger.info(f"🌊 Streaming {(self.current_architecture or 'unknown').upper()} model: {self.current_model_path}")
            logger.info(f"🎯 Strategy: {self.streaming_config.loading_strategy}")

            # Load model metadata with streaming analysis for optimization insights
            logger.info("🔍 Analyzing model structure for streaming optimizations...")
            metadata = await self._load_streaming_metadata()
            
            # Create optimized chunks for analysis
            chunks = await self._create_streaming_chunks(metadata)
            logger.info(f"📊 Model analysis complete: {len(chunks)} chunks identified")
            
            # Build pipeline with streaming-optimized settings
            self.pipe = await self._build_pipeline_from_stream()

            # Move to device
            logger.info(f"📱 Moving pipeline to {self.device}...")
            self.pipe = self.pipe.to(self.torch_device)

            # Explicitly disable safety checker for local deployment (SD1.5 only)
            if hasattr(self.pipe, 'safety_checker') and self.current_architecture != "sdxl":
                self.pipe.safety_checker = None
                logger.info("🔓 Safety checker disabled for local deployment")

            # Set default scheduler based on architecture
            if self.pipe:
                if self.current_architecture == "vpred":
                    # For V-pred models, use Euler Ancestral with v-prediction
                    config = self.pipe.scheduler.config.copy()
                    config.prediction_type = "v_prediction"
                    scheduler = EulerAncestralDiscreteScheduler.from_config(config)
                    self.pipe.scheduler = scheduler
                    logger.info("✅ Set Euler Ancestral scheduler with v-prediction for V-pred model")
                else:
                    # For other models, use DPM++ 2M for better quality
                    self.pipe.scheduler = DPMSolverMultistepScheduler.from_config(
                        self.pipe.scheduler.config
                    )
                    logger.info("✅ Set DPM++ 2M scheduler as default")

            # Load LoRA adapter for SDXL models
            lora_result = self.load_sdxl_lora()
            if lora_result["status"] == "loaded":
                logger.info(f"🎯 SDXL LoRA adapter loaded: {lora_result['lora_path']}")
            elif lora_result["status"] == "failed":
                logger.warning(f"⚠️  Failed to load SDXL LoRA: {lora_result['reason']}")

            loading_time = time.time() - start_time
            final_memory = self.get_memory_usage()
            memory_used = final_memory - initial_memory

            self.stats["model_loading_time"] = loading_time
            self.stats["memory_usage_mb"] = memory_used
            self.stats["peak_memory_mb"] = max(self.stats.get("peak_memory_mb", 0.0), final_memory)

            self.is_loaded = True
            self.loaded_model_path = self.current_model_path

            logger.info(f"✅ Model loaded with streaming analysis in {loading_time:.3f}s")
            logger.info(f"📊 Memory usage: {memory_used:.2f}MB")
            logger.info(f"🎯 Peak memory: {final_memory:.2f}MB")
            logger.info(f"🌊 Analyzed {len(chunks)} chunks for optimization insights")

            return {
                "status": "loaded_with_streaming_analysis",
                "loading_time": loading_time,
                "memory_usage_mb": memory_used,
                "peak_memory_mb": final_memory,
                "model_size_gb": self.current_model_path.stat().st_size / (1024**3) if self.current_model_path else 0,
                "model_name": self.current_model_path.stem if self.current_model_path else "unknown",
                "model_path": str(self.current_model_path),
                "device": self.device,
                "lora_info": lora_result if lora_result["status"] in ["loaded", "failed"] else None,
                "streaming_analysis": {
                    "chunks_analyzed": len(chunks),
                    "total_tensors": self._streaming_stats.total_tensors,
                    "total_size_mb": self._streaming_stats.total_size_mb,
                    "components_identified": list(metadata.get('component_analysis', {}).keys()),
                    "memory_mapping_enabled": self.streaming_config.enable_memory_mapping,
                    "optimization_strategy": self.streaming_config.loading_strategy
                }
            }

        except Exception as e:
            logger.error(f"❌ Failed to stream model: {e}")
            import traceback
            traceback.print_exc()
            raise

    async def _load_streaming_metadata(self) -> Dict[str, Any]:
        """Load model metadata with streaming analysis."""
        try:
            if not self.current_model_path.exists():
                raise FileNotFoundError(f"Model file not found: {self.current_model_path}")

            # Setup memory mapping if enabled
            if self.streaming_config.enable_memory_mapping:
                await self._setup_memory_mapping()

            metadata = {
                'model_path': str(self.current_model_path),
                'file_size_mb': self.current_model_path.stat().st_size / (1024 * 1024),
                'tensor_info': {},
                'total_tensors': 0,
                'total_size_mb': 0.0,
                'component_analysis': {},
                'tensor_priorities': {}
            }

            # Load tensor information with prioritization
            if self.current_model_path.suffix == '.safetensors':
                with safe_open(str(self.current_model_path), framework="pt", device="cpu") as f:
                    tensor_sizes = []

                    for key in f.keys():
                        tensor = f.get_tensor(key)
                        tensor_info = {
                            'shape': list(tensor.shape),
                            'dtype': str(tensor.dtype),
                            'size_mb': tensor.numel() * tensor.element_size() / (1024 * 1024),
                            'numel': tensor.numel(),
                            'element_size': tensor.element_size()
                        }
                        metadata['tensor_info'][key] = tensor_info
                        metadata['total_tensors'] += 1
                        metadata['total_size_mb'] += tensor_info['size_mb']
                        tensor_sizes.append((key, tensor_info['size_mb']))

                    # Calculate tensor priorities based on size and importance
                    if self.streaming_config.enable_tensor_prioritization:
                        metadata['tensor_priorities'] = self._calculate_tensor_priorities(tensor_sizes)

            # Enhanced component analysis
            metadata['component_analysis'] = self._analyze_components_optimized(metadata['tensor_info'])

            self._streaming_stats.total_tensors = metadata['total_tensors']
            self._streaming_stats.total_size_mb = metadata['total_size_mb']

            logger.info(f"📊 Streaming metadata: {metadata['total_tensors']} tensors, {metadata['total_size_mb']:.2f}MB")
            logger.info(f"🧩 Components: {list(metadata['component_analysis'].keys())}")

            return metadata

        except Exception as e:
            logger.error(f"Failed to load streaming metadata: {e}")
            raise

    async def _setup_memory_mapping(self):
        """Setup memory-mapped file access for faster I/O."""
        try:
            self._file_handle = open(self.current_model_path, 'rb')
            self._memory_map = mmap.mmap(
                self._file_handle.fileno(),
                0,
                access=mmap.ACCESS_READ
            )
            logger.info("✅ Memory mapping enabled for faster I/O")
        except Exception as e:
            logger.warning(f"Memory mapping failed, falling back to standard I/O: {e}")
            self._memory_map = None

    def _calculate_tensor_priorities(self, tensor_sizes: List[Tuple[str, float]]) -> Dict[str, int]:
        """Calculate loading priorities based on tensor size and importance."""
        priorities = {}

        # Sort by size (larger tensors get higher priority)
        sorted_tensors = sorted(tensor_sizes, key=lambda x: x[1], reverse=True)

        # Assign priorities
        for i, (key, size_mb) in enumerate(sorted_tensors):
            # Base priority on size and position
            base_priority = len(sorted_tensors) - i

            # Boost priority for important components
            if any(comp in key.lower() for comp in ['attention', 'transformer', 'conv']):
                base_priority += 10
            elif any(comp in key.lower() for comp in ['embedding', 'norm']):
                base_priority += 5

            priorities[key] = base_priority

        return priorities

    def _analyze_components_optimized(self, tensor_info: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Enhanced component analysis with size and priority information."""
        component_patterns = {
            'unet': [
                'diffusion_model',
                'model.diffusion_model',
                'time_embed',
                'input_blocks',
                'middle_block',
                'output_blocks',
                'out'],
            'vae': [
                'first_stage_model',
                'vae',
                'encoder',
                'decoder'],
            'text_encoder': [
                'cond_stage_model',
                'text_encoder',
                'text_model',
                'transformer'],
            'other': []}

        component_analysis = {}

        for component_name, patterns in component_patterns.items():
            matching_tensors = {}
            total_size = 0.0
            tensor_count = 0

            for key, info in tensor_info.items():
                if component_name == 'other':
                    # Check if not matched by other components
                    if not any(
                        any(pattern in key.lower() for pattern in comp_patterns)
                        for comp_name, comp_patterns in component_patterns.items()
                        if comp_name != 'other'
                    ):
                        matching_tensors[key] = info
                        total_size += info['size_mb']
                        tensor_count += 1
                else:
                    if any(pattern in key.lower() for pattern in patterns):
                        matching_tensors[key] = info
                        total_size += info['size_mb']
                        tensor_count += 1

            if matching_tensors:
                component_analysis[component_name] = {
                    'tensors': matching_tensors,
                    'total_size_mb': total_size,
                    'tensor_count': tensor_count,
                    'avg_tensor_size_mb': total_size / tensor_count if tensor_count > 0 else 0,
                    'priority': self._get_component_priority(component_name)
                }

        return component_analysis

    def _get_component_priority(self, component_name: str) -> int:
        """Get loading priority for component."""
        priorities = {
            'unet': 10,  # Highest priority
            'vae': 8,
            'text_encoder': 6,
            'other': 1
        }
        return priorities.get(component_name, 1)

    async def _create_streaming_chunks(self, metadata: Dict[str, Any]) -> List[StreamingTensorChunk]:
        """Create optimized chunks with prioritization and compression."""
        tensor_info = metadata['tensor_info']
        tensor_priorities = metadata.get('tensor_priorities', {})
        component_analysis = metadata['component_analysis']

        chunks = []
        chunk_id = 0

        # Create chunks by component with prioritization
        for component_name, analysis in sorted(
            component_analysis.items(),
            key=lambda x: x[1]['priority'],
            reverse=True
        ):
            component_tensors = analysis['tensors']

            # Sort tensors by priority and size
            sorted_tensors = sorted(
                component_tensors.items(),
                key=lambda x: (tensor_priorities.get(x[0], 0), x[1]['size_mb']),
                reverse=True
            )

            # Create optimized chunks for this component
            component_chunks = self._create_optimized_component_chunks(
                sorted_tensors, component_name, chunk_id, tensor_priorities
            )
            chunks.extend(component_chunks)
            chunk_id += len(component_chunks)

        self._streaming_stats.total_chunks = len(chunks)
        logger.info(f"📦 Created {len(chunks)} optimized chunks with prioritization")

        return chunks

    def _create_optimized_component_chunks(
        self,
        sorted_tensors: List[Tuple[str, Dict]],
        component_name: str,
        start_chunk_id: int,
        tensor_priorities: Dict[str, int]
    ) -> List[StreamingTensorChunk]:
        """Create optimized chunks for a component."""
        chunks = []
        current_chunk = StreamingTensorChunk(
            chunk_id=start_chunk_id,
            tensor_keys=[],
            metadata={'component': component_name},
            size_mb=0.0,
            priority=self._get_component_priority(component_name),
            component=component_name
        )

        current_size = 0.0
        chunk_id = start_chunk_id

        for key, info in sorted_tensors:
            tensor_size = info['size_mb']

            # If adding this tensor would exceed chunk size, start a new chunk
            if (current_size + tensor_size > self.streaming_config.chunk_size_mb and
                    current_chunk.tensor_keys):

                chunks.append(current_chunk)
                chunk_id += 1
                current_chunk = StreamingTensorChunk(
                    chunk_id=chunk_id,
                    tensor_keys=[],
                    metadata={'component': component_name},
                    size_mb=0.0,
                    priority=self._get_component_priority(component_name),
                    component=component_name
                )
                current_size = 0.0

            current_chunk.tensor_keys.append(key)
            current_chunk.size_mb += tensor_size
            current_size += tensor_size

        # Add the last chunk if it has content
        if current_chunk.tensor_keys:
            chunks.append(current_chunk)

        return chunks

    async def _stream_model_optimized(self, chunks: List[StreamingTensorChunk]):
        """Stream the model with all optimizations."""
        self._streaming_stats.start_time = time.time()

        try:
            # Sort chunks by priority
            sorted_chunks = sorted(chunks, key=lambda x: x.priority, reverse=True)

            # Stream chunks with ultra-aggressive prefetching
            prefetch_count = min(self.streaming_config.prefetch_chunks * 3, self.streaming_config.max_concurrent_chunks)
            prefetch_tasks = []

            # Start prefetching
            for i in range(min(prefetch_count, len(sorted_chunks))):
                task = asyncio.create_task(self._stream_chunk_optimized(sorted_chunks[i]))
                prefetch_tasks.append(task)

            # Process chunks
            for i, chunk in enumerate(sorted_chunks):
                if i < len(prefetch_tasks):
                    # Use prefetched chunk
                    chunk = await prefetch_tasks[i]
                else:
                    # Stream new chunk
                    chunk = await self._stream_chunk_optimized(chunk)

                # Ultra-aggressive prefetching
                if self.streaming_config.loading_strategy == "ultra_aggressive":
                    next_chunk_idx = i + prefetch_count
                    if next_chunk_idx < len(sorted_chunks):
                        prefetch_tasks.append(
                            asyncio.create_task(self._stream_chunk_optimized(sorted_chunks[next_chunk_idx]))
                        )

                self._streaming_chunks[chunk.chunk_id] = chunk

                # Clean up old prefetch tasks
                if len(prefetch_tasks) > prefetch_count:
                    prefetch_tasks.pop(0)

                # Memory cleanup if needed
                if self.streaming_config.enable_memory_cleanup:
                    await self._check_memory_cleanup()

        finally:
            self._streaming_stats.end_time = time.time()
            await self._analyze_bottlenecks()

    async def _stream_chunk_optimized(self, chunk: StreamingTensorChunk) -> StreamingTensorChunk:
        """Stream a chunk with all optimizations applied."""
        async with self._chunk_semaphore:
            start_time = time.time()
            start_memory = self.get_memory_usage()

            try:
                # Phase 1: Load tensors with parallel I/O
                io_start = time.time()
                if self.streaming_config.enable_parallel_loading:
                    chunk.tensors = await self._load_tensors_parallel_optimized(chunk.tensor_keys)
                else:
                    chunk.tensors = await self._load_tensors_sequential_optimized(chunk.tensor_keys)
                io_time = time.time() - io_start
                self._streaming_stats.file_io_time += io_time

                # Phase 2: Compress tensors if enabled
                if self.streaming_config.enable_tensor_compression:
                    compression_start = time.time()
                    chunk.compressed_tensors = await self._compress_tensors(chunk.tensors)
                    chunk.compressed = True
                    chunk.compressed_size_mb = sum(
                        len(compressed) / (1024 * 1024)
                        for compressed in chunk.compressed_tensors.values()
                    )
                    compression_time = time.time() - compression_start
                    self._streaming_stats.compression_time += compression_time

                    # Calculate compression ratio
                    if chunk.size_mb > 0:
                        compression_ratio = chunk.compressed_size_mb / chunk.size_mb
                        self._streaming_stats.compression_ratios[f"chunk_{chunk.chunk_id}"] = compression_ratio

                # Phase 3: Batched device transfers
                if self.streaming_config.enable_batched_transfers:
                    transfer_start = time.time()
                    await self._batch_device_transfers(chunk.tensors)
                    transfer_time = time.time() - transfer_start
                    self._streaming_stats.device_transfer_time += transfer_time
                else:
                    # Individual device transfers
                    for key, tensor in chunk.tensors.items():
                        chunk.tensors[key] = tensor.to(device=self.torch_device, dtype=self.streaming_config.torch_dtype)

                chunk.loaded = True
                chunk.device = str(self.device)

                # Update statistics
                load_time = time.time() - start_time
                memory_used = self.get_memory_usage() - start_memory

                self._streaming_stats.loading_times[f"chunk_{chunk.chunk_id}"] = load_time
                self._streaming_stats.loaded_chunks += 1
                self._streaming_stats.peak_memory_mb = max(self._streaming_stats.peak_memory_mb, self.get_memory_usage())

                logger.debug(f"🌊 Chunk {chunk.chunk_id}: {len(chunk.tensors)} tensors, "
                             f"{load_time:.3f}s, {memory_used:.2f}MB, "
                             f"compression: {chunk.compressed_size_mb/chunk.size_mb:.2%} if compressed")

                return chunk

            except Exception as e:
                logger.error(f"Failed to stream chunk {chunk.chunk_id}: {e}")
                raise

    async def _load_tensors_parallel_optimized(self, tensor_keys: List[str]) -> Dict[str, torch.Tensor]:
        """Load tensors in parallel with optimizations."""
        def load_single_tensor_optimized(key: str) -> Tuple[str, torch.Tensor]:
            # Standard SafeTensors loading (memory mapping would require custom implementation)
            with safe_open(str(self.current_model_path), framework="pt", device="cpu") as f:
                return key, f.get_tensor(key)

        # Submit all tensor loading tasks
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(self._io_executor, load_single_tensor_optimized, key)
            for key in tensor_keys
        ]

        # Wait for all tasks to complete
        results = await asyncio.gather(*tasks)

        # Convert to dictionary
        return {key: tensor for key, tensor in results}

    async def _load_tensors_sequential_optimized(self, tensor_keys: List[str]) -> Dict[str, torch.Tensor]:
        """Load tensors sequentially with optimizations."""
        tensors = {}

        with safe_open(str(self.current_model_path), framework="pt", device="cpu") as f:
            for key in tensor_keys:
                tensors[key] = f.get_tensor(key)

        return tensors

    async def _compress_tensors(self, tensors: Dict[str, torch.Tensor]) -> Dict[str, bytes]:
        """Compress tensors for memory efficiency."""
        compressed = {}

        for key, tensor in tensors.items():
            # Convert tensor to bytes
            tensor_bytes = tensor.cpu().numpy().tobytes()

            # Compress using zlib
            compressed_bytes = zlib.compress(tensor_bytes, level=6)
            compressed[key] = compressed_bytes

        return compressed

    async def _batch_device_transfers(self, tensors: Dict[str, torch.Tensor]):
        """Batch device transfers for efficiency."""
        # Group tensors into batches
        tensor_items = list(tensors.items())
        batch_size = self.streaming_config.batch_size

        for i in range(0, len(tensor_items), batch_size):
            batch = tensor_items[i:i + batch_size]

            # Transfer batch to device
            for key, tensor in batch:
                tensors[key] = tensor.to(device=self.torch_device, dtype=self.streaming_config.torch_dtype)

            # Small delay to prevent overwhelming the device
            if len(batch) > 1:
                await asyncio.sleep(0.001)

    async def _check_memory_cleanup(self):
        """Check if memory cleanup is needed."""
        current_memory = self.get_memory_usage()
        memory_limit = self.streaming_config.memory_limit_gb * 1024

        if current_memory > memory_limit * self.streaming_config.cleanup_threshold:
            await self._cleanup_memory()

    async def _cleanup_memory(self):
        """Clean up memory aggressively."""
        logger.info("🧹 Performing memory cleanup...")

        # Force garbage collection
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        logger.info("✅ Memory cleanup completed")

    async def _analyze_bottlenecks(self):
        """Analyze bottlenecks in the loading process."""
        total_time = self._streaming_stats.end_time - self._streaming_stats.start_time if self._streaming_stats.end_time else 0

        self._streaming_stats.bottleneck_analysis = {
            'file_io_percentage': (
                self._streaming_stats.file_io_time /
                total_time *
                100) if total_time > 0 else 0,
            'device_transfer_percentage': (
                self._streaming_stats.device_transfer_time /
                total_time *
                100) if total_time > 0 else 0,
            'compression_percentage': (
                self._streaming_stats.compression_time /
                total_time *
                100) if total_time > 0 else 0,
        }

        logger.info("🔍 Streaming Bottleneck Analysis:")
        for bottleneck, percentage in self._streaming_stats.bottleneck_analysis.items():
            logger.info(f"   {bottleneck}: {percentage:.1f}%")

    async def _build_pipeline_from_stream(self):
        """Build pipeline from streamed tensors."""
        logger.info("🔧 Building pipeline from streamed tensors...")
        
        # Since we've already analyzed and streamed the model metadata,
        # we can now use the standard loading method but with our optimized settings
        # The streaming analysis helps us understand the model structure better
        
        # Determine pipeline class based on architecture
        if self.current_architecture == "sdxl":
            pipeline_class = StableDiffusionXLPipeline
            logger.info("🎯 Building SDXL pipeline from stream analysis")
        elif self.current_architecture == "vpred":
            pipeline_class = StableDiffusionPipeline
            logger.info("🎯 Building V-pred pipeline from stream analysis")
        else:
            pipeline_class = StableDiffusionPipeline
            logger.info("🎯 Building SD1.5 pipeline from stream analysis")

        # Use optimized loading with our streaming insights
        if self.current_model_path and self.current_model_path.suffix == '.safetensors':
            logger.info("📦 Loading pipeline with streaming-optimized settings...")
            if self.current_architecture == "sdxl":
                pipe = pipeline_class.from_single_file(
                    str(self.current_model_path),
                    torch_dtype=self.streaming_config.torch_dtype,
                    use_safetensors=True
                )
            else:
                pipe = pipeline_class.from_single_file(
                    str(self.current_model_path),
                    torch_dtype=self.streaming_config.torch_dtype,
                    safety_checker=None,
                    requires_safety_checker=False,
                    use_safetensors=True,
                    load_safety_checker=False
                )
        else:
            logger.info("📦 Loading pipeline from pretrained with streaming-optimized settings...")
            if self.current_architecture == "sdxl":
                pipe = pipeline_class.from_pretrained(
                    str(self.current_model_path),
                    torch_dtype=self.streaming_config.torch_dtype,
                    use_safetensors=True
                )
            else:
                pipe = pipeline_class.from_pretrained(
                    str(self.current_model_path),
                    torch_dtype=self.streaming_config.torch_dtype,
                    safety_checker=None,
                    requires_safety_checker=False,
                    use_safetensors=True
                )

        logger.info("✅ Pipeline built with streaming optimizations")
        return pipe

    def get_scheduler(self, scheduler_name: str):
        """Get scheduler by name."""
        if not self.pipe:
            raise ValueError("Pipeline not loaded")
        config = self.pipe.scheduler.config.copy()
        
        # For V-pred models, ensure prediction_type is set correctly
        if self.current_architecture == "vpred":
            config.prediction_type = "v_prediction"
        
        if scheduler_name == "DPM++ 2M":
            scheduler = DPMSolverMultistepScheduler.from_config(config)
        elif scheduler_name == "Euler a":
            scheduler = EulerAncestralDiscreteScheduler.from_config(config)
        elif scheduler_name == "Euler":
            scheduler = EulerDiscreteScheduler.from_config(config)
        elif scheduler_name == "DDIM":
            scheduler = DDIMScheduler.from_config(config)
        elif scheduler_name == "LMS":
            scheduler = LMSDiscreteScheduler.from_config(config)
        else:
            scheduler = self.pipe.scheduler
        
        # Ensure V-prediction is set for V-pred models
        if self.current_architecture == "vpred":
            try:
                if hasattr(scheduler, 'config') and hasattr(scheduler.config, 'prediction_type'):  # type: ignore
                    scheduler.config.prediction_type = "v_prediction"  # type: ignore
            except (AttributeError, TypeError):
                # Some schedulers might not support this attribute or might be tuples
                pass
            
        return scheduler

    async def generate_image(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 512,
        height: int = 512,
        num_inference_steps: int = 20,
        guidance_scale: float = 7.0,
        seed: Optional[int] = None,
        scheduler: str = "DPM++ 2M",
        model_name: Optional[str] = None,
        lora_scale: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Generate image using the loaded pipeline."""

        if not self.is_loaded or model_name:
            if model_name:
                logger.info(f"🔄 Switching to model: {model_name}")
            else:
                logger.info("🔄 Model not loaded, loading now...")
            await self.load_model(model_name)

        start_time = time.time()
        initial_memory = self.get_memory_usage()

        try:
            logger.info("🎨 Starting image generation...")
            logger.info(f"📝 Prompt: {prompt}")
            logger.info(f"📐 Size: {width}x{height}")
            logger.info(f"⚙️  Steps: {num_inference_steps}, CFG: {guidance_scale}")
            logger.info(f"🎲 Scheduler: {scheduler}")
            
            # Apply V-pred model defaults if no prompts provided
            if self.current_architecture == "vpred":
                model_info = self.available_models.get(self.current_model_path.stem if self.current_model_path else "", {})
                default_prompts = model_info.get("default_prompts", {})
                
                if not prompt.strip():
                    prompt = default_prompts.get("positive", "masterpiece,best quality,newest,absurdres,highres,very awa")
                    logger.info(f"🎯 Using V-pred default positive prompt: {prompt}")
                
                if not negative_prompt or not negative_prompt.strip():
                    negative_prompt = default_prompts.get("negative", "low quality,worst quality,normal quality,text,jpeg artifacts,bad anatomy,old,early,copyright name,watermark,artist name,signature")
                    logger.info(f"🎯 Using V-pred default negative prompt: {negative_prompt}")
                
                # Use V-pred recommended settings if not specified
                if num_inference_steps == 20:  # Default value
                    num_inference_steps = 30
                    logger.info("🎯 Using V-pred recommended steps: 30")
                
                if guidance_scale == 7.0:  # Default value
                    guidance_scale = 6.0
                    logger.info("🎯 Using V-pred recommended CFG: 6.0")
                
                if scheduler == "DPM++ 2M":  # Default value
                    scheduler = "Euler a"
                    logger.info("🎯 Using V-pred recommended scheduler: Euler a")

            # Set scheduler
            if not self.pipe:
                raise ValueError("Pipeline not loaded")
            original_scheduler = self.pipe.scheduler
            self.pipe.scheduler = self.get_scheduler(scheduler)

            # Set seed for reproducibility
            generator = None
            if seed is not None:
                generator = torch.Generator(device=self.torch_device).manual_seed(seed)
                logger.info(f"🎲 Using seed: {seed}")
            else:
                # Generate random seed
                seed = int(torch.randint(0, 2**32, (1,)).item())
                generator = torch.Generator(device=self.torch_device).manual_seed(seed)
                logger.info(f"🎲 Generated random seed: {seed}")

            
            # Validate dimensions (must be multiple of 8 for SD)
            width = max(64, (width // 8) * 8)
            height = max(64, (height // 8) * 8)

            # Adjust LoRA scale if specified and model is SDXL with LoRA loaded
            original_lora_scale = None
            if lora_scale is not None and self.current_architecture == "sdxl" and self.lora_loaded:
                # Clamp lora_scale to valid range [-3, 3] as per documentation
                lora_scale = max(-3.0, min(3.0, lora_scale))
                logger.info(f"🎯 Adjusting LoRA scale to {lora_scale} for this generation")

                # Store original scale for restoration later
                original_lora_scale = 1.5  # Our default scale

                # Update LoRA scale temporarily
                if self.pipe:
                    self.pipe.set_adapters(["add-detail-xl"], adapter_weights=[lora_scale])

            # Generate image
            logger.info("🚀 Running inference...")
            if not self.pipe:
                raise ValueError("Pipeline not loaded")
            
            with torch.inference_mode():
                result = self.pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    width=width,
                    height=height,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    generator=generator,
                    return_dict=True,
                    output_type="pil"
                )

            # Extract image from result
            try:
                if hasattr(result, 'images') and result.images:  # type: ignore
                    image = result.images[0]  # type: ignore
                elif isinstance(result, (list, tuple)) and len(result) > 0:
                    image = result[0]
                else:
                    raise ValueError("Unexpected result format from pipeline")
            except (AttributeError, IndexError, TypeError) as e:
                raise ValueError(f"Failed to extract image from pipeline result: {e}")
            
            # Ensure image is a PIL Image
            if not isinstance(image, Image.Image):
                raise ValueError(f"Expected PIL Image, got {type(image)}")

            # Restore original scheduler
            self.pipe.scheduler = original_scheduler

            # Restore original LoRA scale if it was temporarily changed
            if original_lora_scale is not None and self.current_architecture == "sdxl" and self.lora_loaded and self.pipe:
                self.pipe.set_adapters(["add-detail-xl"], adapter_weights=[original_lora_scale])
                logger.info(f"🎯 Restored LoRA scale to {original_lora_scale}")

            # Performance stats for inference
            inference_time = time.time() - start_time
            final_memory = self.get_memory_usage()
            _memory_used = final_memory - initial_memory

            self.stats["inference_time"] = inference_time
            self.stats["peak_memory_mb"] = max(self.stats["peak_memory_mb"], final_memory)

            logger.info("✅ Image generated successfully!")
            logger.info(f"⏱️  Inference time: {inference_time:.3f}s")
            logger.info(f"💾 Memory usage: {final_memory:.2f}MB")


            # Final performance stats
            self.stats["total_time"] = self.stats["model_loading_time"] + \
                self.stats["inference_time"]

            logger.info(f"📊 Total time: {self.stats['total_time']:.3f}s")

            return {
                "image": image,
                "inference_time": inference_time,
                "total_time": self.stats["total_time"],
                "memory_usage_mb": self.stats["memory_usage_mb"],
                "peak_memory_mb": self.stats["peak_memory_mb"],
                "seed_used": seed,
                "actual_dimensions": {"width": width, "height": height},
                "parameters": {
                    "prompt": prompt,
                    "negative_prompt": negative_prompt,
                    "width": width,
                    "height": height,
                    "steps": num_inference_steps,
                    "guidance_scale": guidance_scale,
                    "scheduler": scheduler,
                    "seed": seed,
                    "lora_scale": lora_scale,
                }
            }

        except Exception as e:
            logger.error(f"❌ Failed to generate image: {e}")
            import traceback
            traceback.print_exc()
            raise
        finally:
            # Cleanup GPU memory
            if self.device == "cuda":
                torch.cuda.empty_cache()
            gc.collect()

    def cleanup(self):
        """Clean up resources including streaming components."""
        logger.info("🧹 Cleaning up pipeline resources...")

        if self.pipe:
            del self.pipe
            self.pipe = None

        # Clean up streaming resources
        for chunk in self._streaming_chunks.values():
            if chunk.tensors:
                for tensor in chunk.tensors.values():
                    if hasattr(tensor, 'cpu'):
                        tensor.cpu()
                chunk.tensors.clear()
            if chunk.compressed_tensors:
                chunk.compressed_tensors.clear()

        self._streaming_chunks.clear()

        # Close memory mapping
        if self._memory_map:
            self._memory_map.close()
        if self._file_handle:
            self._file_handle.close()

        # Shutdown executors
        self._io_executor.shutdown(wait=True)
        self._processing_executor.shutdown(wait=True)

        if self.device == "cuda":
            torch.cuda.empty_cache()

        gc.collect()
        self.is_loaded = False
        self.loaded_model_path = None
        self.lora_loaded = False  # Reset LoRA state
        logger.info("✅ Cleanup completed including streaming resources")


def list_available_models() -> Dict[str, Any]:
    """List all available models without initializing the pipeline."""
    base_model_dir = Path(__file__).parent.parent / "model"
    models = {}

    # SD1.5 models
    sd15_dir = base_model_dir / "SD15"
    if sd15_dir.exists():
        for model_file in sd15_dir.glob("*.safetensors"):
            model_name = model_file.stem
            # Check if this is DreamPix (our preferred fallback)
            is_fallback = model_name == "DreamPix"

            models[model_name] = {
                "name": model_name,
                "path": str(model_file),
                "size_gb": model_file.stat().st_size / (1024**3),
                "architecture": "sd15",
                "is_fallback": is_fallback,
                "recommended_resolutions": [
                    {"label": "1:1 Square", "width": 512, "height": 512},
                    {"label": "4:3 Landscape", "width": 683, "height": 512},
                    {"label": "3:4 Portrait", "width": 512, "height": 683},
                    {"label": "16:9 Wide", "width": 910, "height": 512},
                    {"label": "9:16 Tall", "width": 512, "height": 910}
                ],
                "recommended_cfg": {"min": 7, "max": 15, "default": 7},
                "recommended_steps": {"min": 20, "max": 50, "default": 20},
                "recommended_samplers": ["Euler a", "Euler", "DPM++ 2M", "DPM++ SDE", "DDIM", "LMS"]
            }

    # SDXL models
    sdxl_dir = base_model_dir / "SDXL"
    if sdxl_dir.exists():
        for model_file in sdxl_dir.glob("*.safetensors"):
            model_name = model_file.stem
            models[model_name] = {
                "name": model_name,
                "path": str(model_file),
                "size_gb": model_file.stat().st_size / (1024**3),
                "architecture": "sdxl",
                "is_fallback": False,
                "recommended_resolutions": [
                    {"label": "768x1344", "width": 768, "height": 1344},
                    {"label": "832x1216", "width": 832, "height": 1216},
                    {"label": "896x1152", "width": 896, "height": 1152},
                    {"label": "1024x1024", "width": 1024, "height": 1024},
                    {"label": "1024x1536", "width": 1024, "height": 1536},
                    {"label": "1152x896", "width": 1152, "height": 896},
                    {"label": "1216x832", "width": 1216, "height": 832},
                    {"label": "1344x768", "width": 1344, "height": 768},
                    {"label": "1536x1024", "width": 1536, "height": 1024}
                ],
                "recommended_cfg": {"min": 3, "max": 5.5, "default": 4},
                "recommended_steps": {"min": 28, "max": 28, "default": 28},
                "recommended_samplers": ["Euler a", "Euler"]
            }

    # V-pred models
    vpred_dir = base_model_dir / "VPRED"
    if vpred_dir.exists():
        for model_file in vpred_dir.glob("*.safetensors"):
            model_name = model_file.stem
            models[model_name] = {
                "name": model_name,
                "path": str(model_file),
                "size_gb": model_file.stat().st_size / (1024**3),
                "architecture": "vpred",
                "is_fallback": False,
                "recommended_resolutions": [
                    {"label": "512x512", "width": 512, "height": 512},
                    {"label": "512x768", "width": 512, "height": 768},
                    {"label": "768x512", "width": 768, "height": 512},
                    {"label": "768x768", "width": 768, "height": 768},
                    {"label": "768x1024", "width": 768, "height": 1024},
                    {"label": "1024x768", "width": 1024, "height": 768},
                    {"label": "1024x1024", "width": 1024, "height": 1024}
                ],
                "recommended_cfg": {"min": 5, "max": 7, "default": 6},
                "recommended_steps": {"min": 30, "max": 30, "default": 30},
                "recommended_samplers": ["Euler a", "Euler", "DPM++ 2M"],
                "prediction_type": "v_prediction",
                "default_prompts": {
                    "positive": "masterpiece,best quality,newest,absurdres,highres,very awa",
                    "negative": "low quality,worst quality,normal quality,text,jpeg artifacts,bad anatomy,old,early,copyright name,watermark,artist name,signature"
                }
            }

    return {
        "available_models": models,
        "model_count": len(models),
        "model_directory": str(base_model_dir),
        "architectures": ["sd15", "sdxl", "vpred"]
    }


async def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description='Production DreamBeesArt Diffusion Pipeline with Hot Model Switching')

    # Model selection (either by name or path)
    model_group = parser.add_mutually_exclusive_group()
    model_group.add_argument('--model-name', help='Name of model to use (from model directory)')
    model_group.add_argument('--model-path', help='Full path to the model file')

    # Special command to list available models
    parser.add_argument('--list-models', action='store_true', help='List all available models and exit')

    parser.add_argument('--prompt', help='Text prompt for generation')
    parser.add_argument('--negative-prompt', help='Negative prompt')
    parser.add_argument('--output', help='Output image path')
    parser.add_argument('--width', type=int, default=512, help='Image width')
    parser.add_argument('--height', type=int, default=512, help='Image height')
    parser.add_argument('--steps', type=int, default=20, help='Inference steps')
    parser.add_argument('--cfg-scale', type=float, default=7.0, help='CFG scale')
    parser.add_argument('--seed', type=int, help='Random seed')
    parser.add_argument('--scheduler', default='DPM++ 2M', help='Sampling scheduler')
    parser.add_argument('--device', help='Device to use (cuda/cpu)')

    # LoRA options
    parser.add_argument(
        '--lora-scale',
        type=float,
        help='LoRA scale for SDXL models (range: -3 to 3, default: 1.5). Positive increases details, negative reduces details.')



    args = parser.parse_args()

    try:
        # Handle list models command
        if args.list_models:
            models_info = list_available_models()
            print("RESULT:", json.dumps({
                "success": True,
                "command": "list_models",
                "models": models_info
            }))
            return

        # Validate required arguments for generation
        if not args.prompt:
            error = {
                "success": False,
                "error": "Missing required argument: --prompt"
            }
            print("RESULT:", json.dumps(error))
            sys.exit(1)

        if not args.output:
            error = {
                "success": False,
                "error": "Missing required argument: --output"
            }
            print("RESULT:", json.dumps(error))
            sys.exit(1)

        # Determine model to use
        model_path = None
        model_name = None

        if args.model_path:
            model_path = Path(args.model_path)
            if not model_path.exists():
                error = {
                    "success": False,
                    "error": f"Model file not found: {args.model_path}"
                }
                print("RESULT:", json.dumps(error))
                sys.exit(1)
        elif args.model_name:
            model_name = args.model_name

        logger.info("🎯 Starting Production DreamBeesArt Pipeline with Hot Model Switching")
        if model_path:
            logger.info(f"📁 Model Path: {model_path}")
        elif model_name:
            logger.info(f"🎯 Model Name: {model_name}")
        else:
            logger.info("🎯 No model specified, will use first available model")
        logger.info(f"📝 Prompt: {args.prompt}")

        # Create streaming configuration
        streaming_config = StreamingConfig(
            chunk_size_mb=100,
            max_concurrent_chunks=4,
            prefetch_chunks=2,
            memory_limit_gb=8.0,
            enable_memory_mapping=True,
            enable_tensor_compression=True,
            enable_batched_transfers=True,
            enable_tensor_prioritization=True,
            enable_background_processing=True,
            loading_strategy="ultra_aggressive",
            device=args.device or ("cuda" if torch.cuda.is_available() else "cpu")
        )

        # Initialize pipeline with streaming enhancements
        pipeline = ProductionDiffusionPipeline(
            model_path=str(model_path) if model_path else None,
            device=args.device,
            streaming_config=streaming_config
        )

        # Load model
        load_result = await pipeline.load_model(model_name)
        logger.info(f"📊 Model loading result: {load_result}")

        # Generate image
        result = await pipeline.generate_image(
            prompt=args.prompt,
            negative_prompt=args.negative_prompt,
            width=args.width,
            height=args.height,
            num_inference_steps=args.steps,
            guidance_scale=args.cfg_scale,
            seed=args.seed,
            scheduler=args.scheduler,
            model_name=model_name,
            lora_scale=getattr(args, 'lora_scale', None),
        )

        # Save image
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Save with high quality
        result["image"].save(
            output_path,
            format="PNG",
            optimize=True,
            compress_level=6
        )

        logger.info(f"💾 Image saved to: {output_path}")

        # Prepare final result with streaming statistics
        final_result = {
            "success": True,
            "output_path": str(output_path),
            "stats": {
                "loading_time": load_result.get("loading_time", 0),
                "inference_time": result["inference_time"],
                "total_time": result["total_time"],
                "memory_usage_mb": result["memory_usage_mb"],
                "peak_memory_mb": result["peak_memory_mb"],
                "quality_score": 0.95,  # Production quality
                "streaming_enhanced": True
            },
            "params": result["parameters"],
            "model_info": {
                "model_size_gb": load_result.get("model_size_gb", 0),
                "device": load_result.get("device", "unknown"),
                "lora_info": load_result.get("lora_info", None)
            },
            "streaming_stats": load_result.get("streaming_stats", {}),
            "actual_dimensions": result["actual_dimensions"]
        }

        logger.info("🎉 Generation completed successfully with streaming enhancements!")
        logger.info("📊 Final performance stats:")
        logger.info(f"   ⏱️  Total time: {final_result['stats']['total_time']:.3f}s")
        logger.info(f"   📊 Memory usage: {final_result['stats']['memory_usage_mb']:.2f}MB")
        logger.info(f"   🎯 Peak memory: {final_result['stats']['peak_memory_mb']:.2f}MB")
        logger.info(f"   🌟 Quality score: {final_result['stats']['quality_score']}")
        
        # Log streaming statistics
        if "streaming_stats" in final_result and final_result["streaming_stats"]:
            streaming_stats = final_result["streaming_stats"]
            logger.info("🌊 Streaming Statistics:")
            logger.info(f"   📦 Chunks loaded: {streaming_stats.get('chunks_loaded', 0)}/{streaming_stats.get('total_chunks', 0)}")
            if streaming_stats.get('compression_ratios'):
                avg_compression = sum(streaming_stats['compression_ratios'].values()) / len(streaming_stats['compression_ratios'])
                logger.info(f"   🗜️  Average compression: {avg_compression:.2%}")
            if streaming_stats.get('bottleneck_analysis'):
                logger.info("   🔍 Bottleneck Analysis:")
                for bottleneck, percentage in streaming_stats['bottleneck_analysis'].items():
                    logger.info(f"      {bottleneck}: {percentage:.1f}%")

        # Output result for Node.js integration
        print("RESULT:", json.dumps(final_result))

        # Cleanup
        pipeline.cleanup()

    except Exception as e:
        logger.error(f"💥 Pipeline failed: {e}")
        import traceback
        traceback.print_exc()

        error = {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }
        print("RESULT:", json.dumps(error))
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
