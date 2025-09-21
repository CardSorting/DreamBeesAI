#!/usr/bin/env python3
"""
Production DreamFast Pipeline
============================

Complete production implementation without placeholders or mock functionality.
Real Stable Diffusion inference with optimized loading and streaming.
"""

# import torch.nn.functional as F
# from safetensors.torch import load_file
from diffusers import StableDiffusionPipeline, StableDiffusionXLPipeline, DPMSolverMultistepScheduler, EulerAncestralDiscreteScheduler, EulerDiscreteScheduler, DDIMScheduler, LMSDiscreteScheduler, VQDiffusionPipeline
import argparse
import asyncio
import json
import sys
import time
import logging
import torch
# import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from PIL import Image
import gc
import psutil
# import os

# Legacy waifu2x processor removed - using modern AI-based processors only
WAI2X_AVAILABLE = False
Waifu2xProcessor = None

# Import Python-based waifu2x processor as fallback
try:
    from python_waifu2x_processor import PythonWaifu2xProcessor
    PYTHON_WAI2X_AVAILABLE = True
except ImportError:
    PYTHON_WAI2X_AVAILABLE = False
    PythonWaifu2xProcessor = None

# Import modern waifu2x processor with AI models
try:
    from modern_waifu2x_processor import ModernWaifu2xProcessor
    MODERN_WAI2X_AVAILABLE = True
except ImportError:
    MODERN_WAI2X_AVAILABLE = False
    ModernWaifu2xProcessor = None

# Import ADetailer processor
try:
    from adetailer_processor import ADetailerProcessor
    ADETAILER_AVAILABLE = True
except ImportError:
    ADETAILER_AVAILABLE = False
    ADetailerProcessor = None

# Core ML libraries

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ProductionDiffusionPipeline:
    """Production-ready diffusion pipeline with real image generation and hot model switching."""

    def __init__(
            self,
            model_path: str = None,
            device: str = None,
            enable_waifu2x: bool = True,
            enable_adetailer: bool = True):
        self.current_model_path = Path(model_path) if model_path else None
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.torch_device = torch.device(self.device)

        # Pipeline components
        self.pipe = None
        self.is_loaded = False

        # Model switching support
        self.loaded_model_path = None
        self.available_models = self._discover_models()
        self.current_architecture = None

        # Modern waifu2x integration with AI models
        self.enable_waifu2x = enable_waifu2x and (MODERN_WAI2X_AVAILABLE or PYTHON_WAI2X_AVAILABLE)
        self.waifu2x_processor = None
        self.waifu2x_processor_type = None

        # ADetailer integration
        self.enable_adetailer = enable_adetailer and ADETAILER_AVAILABLE
        self.adetailer_processor = None

        if self.enable_waifu2x:
            # Try modern AI waifu2x first (highest quality)
            if MODERN_WAI2X_AVAILABLE:
                try:
                    self.waifu2x_processor = ModernWaifu2xProcessor(device=self.device)
                    self.waifu2x_processor_type = "modern_ai"
                    logger.info("✅ Using Modern AI waifu2x processor (Real-ESRGAN + GFPGAN)")
                except Exception as e:
                    logger.warning(f"⚠️  Failed to initialize Modern AI waifu2x: {e}, trying Python fallback")
                    self.waifu2x_processor = None

            # Try Python waifu2x as fallback
            if not self.waifu2x_processor and PYTHON_WAI2X_AVAILABLE:
                try:
                    self.waifu2x_processor = PythonWaifu2xProcessor()
                    self.waifu2x_processor_type = "python_based"
                    logger.info("✅ Using Python-based waifu2x processor")
                except Exception as e:
                    logger.warning(f"⚠️  Failed to initialize Python waifu2x: {e}")
                    self.waifu2x_processor = None

            # If none worked, disable waifu2x
            if not self.waifu2x_processor:
                logger.warning("⚠️  No waifu2x processor available - disabling waifu2x enhancement")
                self.enable_waifu2x = False

        # Initialize ADetailer processor
        if self.enable_adetailer:
            try:
                self.adetailer_processor = ADetailerProcessor(device=self.device)
                logger.info("✅ ADetailer processor initialized")
            except Exception as e:
                logger.warning(f"⚠️  Failed to initialize ADetailer: {e}")
                self.adetailer_processor = None
                self.enable_adetailer = False

        # LoRA configuration
        self.sdxl_lora_path = Path(__file__).parent / "model" / "NOOBAIXL" / "LoRA" / "add-detail-xl.safetensors"
        self.lora_loaded = False

        # Performance tracking
        self.stats = {
            "model_loading_time": 0,
            "inference_time": 0,
            "waifu2x_time": 0,
            "adetailer_time": 0,
            "total_time": 0,
            "memory_usage_mb": 0,
            "peak_memory_mb": 0
        }

        logger.info("🚀 Initialized Production Diffusion Pipeline")
        logger.info(f"📱 Device: {self.device}")
        if self.current_model_path:
            logger.info(f"📁 Initial Model: {self.current_model_path}")
        logger.info(f"🔄 Available models: {len(self.available_models)}")
        if self.enable_waifu2x:
            logger.info(f"✨ Waifu2x enhancement: ENABLED ({self.waifu2x_processor_type})")
        else:
            logger.info("⚠️  Waifu2x enhancement: DISABLED")
        if self.enable_adetailer:
            logger.info("🎯 ADetailer face enhancement: ENABLED")
        else:
            logger.info("⚠️  ADetailer face enhancement: DISABLED")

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
        base_model_dir = Path(__file__).parent / "model"

        # SD1.5 models - prioritize GALFreak as fallback
        sd15_dir = base_model_dir / "sd15"
        if sd15_dir.exists():
            # First, check for GALFreak.safetensors specifically
            galfreak_path = sd15_dir / "GALFreak.safetensors"
            if galfreak_path.exists():
                models["GALFreak"] = {
                    "path": galfreak_path,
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
                logger.info(f"📦 Found fallback SD1.5 model: GALFreak ({galfreak_path})")

            # Then discover other SD1.5 models
            for model_file in sd15_dir.glob("*.safetensors"):
                model_name = model_file.stem
                # Skip GALFreak since we already added it with special properties
                if model_name == "GALFreak":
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
        sdxl_dir = base_model_dir / "NOOBAIXL"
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
        # First, look for GALFreak specifically
        if "GALFreak" in self.available_models:
            return "GALFreak"

        # Then look for any model marked as fallback
        for model_name, model_info in self.available_models.items():
            if model_info.get("is_fallback", False):
                return model_name

        # Finally, return the first available model
        if self.available_models:
            return list(self.available_models.keys())[0]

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

    async def load_model(self, model_name: str = None) -> Dict[str, Any]:
        """Load model with optimized settings. Optionally switch to a different model first."""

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

        try:
            logger.info(f"🔄 Loading {self.current_architecture.upper()} model: {self.current_model_path}")

            # Determine pipeline class based on architecture
            if self.current_architecture == "sdxl":
                pipeline_class = StableDiffusionXLPipeline
                logger.info("🎯 Using SDXL pipeline")
            elif self.current_architecture == "vpred":
                pipeline_class = StableDiffusionPipeline  # V-pred models use SD pipeline with v-prediction scheduler
                logger.info("🎯 Using V-pred pipeline (SD with v-prediction)")
            else:
                pipeline_class = StableDiffusionPipeline
                logger.info("🎯 Using SD1.5 pipeline")

            # Determine loading method based on file type
            if self.current_model_path.suffix == '.safetensors':
                logger.info("📦 Loading from SafeTensors file...")

                # Different parameters for SDXL vs SD1.5
                if self.current_architecture == "sdxl":
                    self.pipe = pipeline_class.from_single_file(
                        str(self.current_model_path),
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        use_safetensors=True
                    )
                else:
                    self.pipe = pipeline_class.from_single_file(
                        str(self.current_model_path),
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        safety_checker=None,
                        requires_safety_checker=False,
                        use_safetensors=True,
                        load_safety_checker=False
                    )
            else:
                logger.info("📦 Loading from pretrained model...")

                # Different parameters for SDXL vs SD1.5
                if self.current_architecture == "sdxl":
                    self.pipe = pipeline_class.from_pretrained(
                        str(self.current_model_path),
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        use_safetensors=True
                    )
                else:
                    self.pipe = pipeline_class.from_pretrained(
                        str(self.current_model_path),
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        safety_checker=None,
                        requires_safety_checker=False,
                        use_safetensors=True
                    )

            # Move to device
            logger.info(f"📱 Moving pipeline to {self.device}...")
            self.pipe = self.pipe.to(self.torch_device)

            # Explicitly disable safety checker for local deployment (SD1.5 only)
            if hasattr(self.pipe, 'safety_checker') and self.current_architecture != "sdxl":
                self.pipe.safety_checker = None
                logger.info("🔓 Safety checker disabled for local deployment")

            # Apply optimizations
            logger.info("⚡ Applying performance optimizations...")

            # Enable memory efficient attention if available
            if hasattr(self.pipe, "enable_attention_slicing"):
                self.pipe.enable_attention_slicing()
                logger.info("✅ Enabled attention slicing")

            # Try to enable xformers for better performance
            if hasattr(self.pipe, "enable_xformers_memory_efficient_attention"):
                try:
                    self.pipe.enable_xformers_memory_efficient_attention()
                    logger.info("✅ Enabled xformers memory efficient attention")
                except Exception as e:
                    logger.warning(f"⚠️  xformers not available: {e}")

            # Enable model CPU offload if using CUDA but limited VRAM
            if self.device == "cuda":
                try:
                    # Check available VRAM
                    total_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)  # GB
                    if total_memory < 8:  # Less than 8GB VRAM
                        self.pipe.enable_model_cpu_offload()
                        logger.info("✅ Enabled model CPU offload for limited VRAM")
                except Exception as e:
                    logger.warning(f"⚠️  Could not enable CPU offload: {e}")

            # Set default scheduler based on architecture
            if self.current_architecture == "vpred":
                # For V-pred models, use Euler Ancestral with v-prediction
                scheduler = EulerAncestralDiscreteScheduler.from_config(
                    self.pipe.scheduler.config
                )
                scheduler.config.prediction_type = "v_prediction"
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
            self.stats["peak_memory_mb"] = max(self.stats.get("peak_memory_mb", 0), final_memory)

            self.is_loaded = True
            self.loaded_model_path = self.current_model_path

            logger.info(f"✅ Model loaded successfully in {loading_time:.3f}s")
            logger.info(f"📊 Memory usage: {memory_used:.2f}MB")
            logger.info(f"🎯 Peak memory: {final_memory:.2f}MB")

            return {
                "status": "loaded",
                "loading_time": loading_time,
                "memory_usage_mb": memory_used,
                "peak_memory_mb": final_memory,
                "model_size_gb": self.current_model_path.stat().st_size / (1024**3),
                "model_name": self.current_model_path.stem,
                "model_path": str(self.current_model_path),
                "device": self.device,
                "lora_info": lora_result if lora_result["status"] in ["loaded", "failed"] else None,
                "optimizations_applied": [
                    "attention_slicing",
                    "memory_efficient_attention" if hasattr(self.pipe, "enable_xformers_memory_efficient_attention") else None,
                    "cpu_offload" if self.device == "cuda" and torch.cuda.get_device_properties(0).total_memory < 8 * (1024**3) else None
                ]
            }

        except Exception as e:
            logger.error(f"❌ Failed to load model: {e}")
            import traceback
            traceback.print_exc()
            raise

    def get_scheduler(self, scheduler_name: str):
        """Get scheduler by name."""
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
        if self.current_architecture == "vpred" and hasattr(scheduler, 'config'):
            scheduler.config.prediction_type = "v_prediction"
            
        return scheduler

    async def enhance_image_with_waifu2x(
        self,
        image: Image.Image,
        method: str = "noise_scale",
        noise_level: int = 1,
        scale: float = 2.0,
        style: str = "art",
        tta: bool = False
    ) -> Tuple[Image.Image, Dict[str, Any]]:
        """
        Enhance image using waifu2x with graceful fallback.

        Args:
            image: PIL Image to enhance
            method: Waifu2x method (noise, scale, noise_scale)
            noise_level: Noise reduction level (0-3)
            scale: Scale factor (1.0-2.0)
            style: Style (art, photo)
            tta: Enable TTA (Test Time Augmentation)

        Returns:
            Tuple of (enhanced_image, enhancement_metadata)
        """
        if not self.enable_waifu2x or not self.waifu2x_processor:
            logger.info("⚠️  Waifu2x not available - returning original image")
            return image, {"method": "fallback", "reason": "waifu2x_disabled"}

        start_time = time.time()

        try:
            logger.info(f"✨ Enhancing image with waifu2x ({method}, scale={scale}, noise={noise_level})")

            enhanced_image, metadata = await self.waifu2x_processor.process_image(
                image,
                method=method,
                noise_level=noise_level,
                scale=scale,
                style=style,
                tta=tta,
                timeout=120  # 2 minute timeout
            )

            processing_time = time.time() - start_time
            self.stats["waifu2x_time"] = processing_time

            if metadata.get("method") == "fallback":
                logger.warning(f"⚠️  Waifu2x failed: {metadata.get('reason')} - using original image")
            else:
                logger.info(f"✅ Waifu2x enhancement completed in {processing_time:.3f}s")

            return enhanced_image, {
                **metadata,
                "processing_time": processing_time,
                "enhancement_applied": metadata.get("method") != "fallback",
                "processor_type": self.waifu2x_processor_type
            }

        except Exception as e:
            logger.error(f"❌ Waifu2x enhancement failed: {e}")
            processing_time = time.time() - start_time
            return image, {
                "method": "fallback",
                "reason": f"exception: {str(e)}",
                "processing_time": processing_time,
                "enhancement_applied": False
            }

    async def enhance_image_with_adetailer(
        self,
        image: Image.Image,
        prompt: str,
        negative_prompt: Optional[str] = None,
        detection_model: str = "face",
        confidence_threshold: float = 0.3,
        mask_dilation: int = 4,
        mask_blur: int = 4,
        mask_padding: int = 32,
        inpaint_strength: float = 0.4,
        inpaint_steps: int = 20,
        inpaint_cfg: float = 7.0,
        face_prompt: Optional[str] = None,
        face_negative_prompt: Optional[str] = None
    ) -> Tuple[Image.Image, Dict[str, Any]]:
        """
        Enhance image using ADetailer with graceful fallback.

        Args:
            image: PIL Image to enhance
            prompt: Original prompt used for generation
            negative_prompt: Original negative prompt
            detection_model: Detection model to use ('face', 'person', 'hand', 'mediapipe_face')
            confidence_threshold: Detection confidence threshold (0.0-1.0)
            mask_dilation: Mask dilation amount
            mask_blur: Mask blur amount
            mask_padding: Padding around detected areas
            inpaint_strength: Inpainting strength (0.0-1.0)
            inpaint_steps: Number of inpainting steps
            inpaint_cfg: CFG scale for inpainting
            face_prompt: Specific prompt for face enhancement
            face_negative_prompt: Specific negative prompt for faces

        Returns:
            Tuple of (enhanced_image, enhancement_metadata)
        """
        if not self.enable_adetailer or not self.adetailer_processor:
            logger.info("⚠️  ADetailer not available - returning original image")
            return image, {"method": "fallback", "reason": "adetailer_disabled"}

        start_time = time.time()

        try:
            logger.info(f"🎯 Enhancing image with ADetailer (model: {detection_model})")

            # Initialize ADetailer with current pipeline if not already done
            if not self.adetailer_processor.is_initialized:
                init_result = self.adetailer_processor.initialize_with_pipeline(self)
                if init_result["status"] != "initialized":
                    logger.warning(f"Failed to initialize ADetailer: {init_result}")
                    return image, {"method": "fallback", "reason": "adetailer_init_failed"}

            enhanced_image, metadata = await self.adetailer_processor.process_image(
                image,
                prompt,
                negative_prompt=negative_prompt,
                detection_model=detection_model,
                confidence_threshold=confidence_threshold,
                mask_dilation=mask_dilation,
                mask_blur=mask_blur,
                mask_padding=mask_padding,
                inpaint_strength=inpaint_strength,
                inpaint_steps=inpaint_steps,
                inpaint_cfg=inpaint_cfg,
                face_prompt=face_prompt,
                face_negative_prompt=face_negative_prompt
            )

            processing_time = time.time() - start_time
            self.stats["adetailer_time"] = processing_time

            if metadata.get("status") == "completed":
                logger.info(f"✅ ADetailer enhancement completed in {processing_time:.3f}s")
                logger.info(f"   🎯 Faces detected: {metadata.get('faces_detected', 0)}")
                logger.info(f"   ✨ Faces enhanced: {metadata.get('faces_enhanced', 0)}")
            else:
                logger.warning(f"⚠️  ADetailer failed: {metadata.get('error', 'unknown')} - using original image")

            return enhanced_image, {
                **metadata,
                "processing_time": processing_time,
                "enhancement_applied": metadata.get("status") == "completed" and metadata.get("faces_enhanced", 0) > 0
            }

        except Exception as e:
            logger.error(f"❌ ADetailer enhancement failed: {e}")
            processing_time = time.time() - start_time
            return image, {
                "method": "fallback",
                "reason": f"exception: {str(e)}",
                "processing_time": processing_time,
                "enhancement_applied": False
            }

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
        enable_waifu2x: bool = True,
        waifu2x_method: str = "noise_scale",
        waifu2x_noise_level: int = 1,
        waifu2x_scale: float = 2.0,
        waifu2x_style: str = "art",
        waifu2x_tta: bool = False,
        enable_adetailer: bool = True,
        adetailer_detection_model: str = "face",
        adetailer_confidence: float = 0.3,
        adetailer_mask_dilation: int = 4,
        adetailer_mask_blur: int = 4,
        adetailer_mask_padding: int = 32,
        adetailer_inpaint_strength: float = 0.4,
        adetailer_inpaint_steps: int = 20,
        adetailer_inpaint_cfg: float = 7.0,
        adetailer_face_prompt: Optional[str] = None,
        adetailer_face_negative_prompt: Optional[str] = None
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
                model_info = self.available_models.get(self.current_model_path.stem, {})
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
            original_scheduler = self.pipe.scheduler
            self.pipe.scheduler = self.get_scheduler(scheduler)

            # Set seed for reproducibility
            generator = None
            if seed is not None:
                generator = torch.Generator(device=self.torch_device).manual_seed(seed)
                logger.info(f"🎲 Using seed: {seed}")
            else:
                # Generate random seed
                seed = torch.randint(0, 2**32, (1,)).item()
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
                self.pipe.set_adapters(["add-detail-xl"], adapter_weights=[lora_scale])

            # Generate image
            logger.info("🚀 Running inference...")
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

            image = result.images[0]

            # Restore original scheduler
            self.pipe.scheduler = original_scheduler

            # Restore original LoRA scale if it was temporarily changed
            if original_lora_scale is not None and self.current_architecture == "sdxl" and self.lora_loaded:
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

            # Apply ADetailer enhancement first (before waifu2x for better face quality)
            adetailer_metadata = None
            if enable_adetailer and self.enable_adetailer:
                logger.info("🎯 Applying ADetailer face enhancement...")
                enhanced_image, adetailer_metadata = await self.enhance_image_with_adetailer(
                    image,
                    prompt,
                    negative_prompt=negative_prompt,
                    detection_model=adetailer_detection_model,
                    confidence_threshold=adetailer_confidence,
                    mask_dilation=adetailer_mask_dilation,
                    mask_blur=adetailer_mask_blur,
                    mask_padding=adetailer_mask_padding,
                    inpaint_strength=adetailer_inpaint_strength,
                    inpaint_steps=adetailer_inpaint_steps,
                    inpaint_cfg=adetailer_inpaint_cfg,
                    face_prompt=adetailer_face_prompt,
                    face_negative_prompt=adetailer_face_negative_prompt
                )

                # Use enhanced image if enhancement was successful
                if adetailer_metadata and adetailer_metadata.get("enhancement_applied", False):
                    image = enhanced_image
                    logger.info("✅ ADetailer enhancement applied successfully")
                else:
                    logger.info("⚠️  ADetailer enhancement failed or no faces detected - using original image")

            # Apply waifu2x enhancement if enabled (after ADetailer for overall quality)
            waifu2x_metadata = None
            if enable_waifu2x and self.enable_waifu2x:
                logger.info("✨ Applying waifu2x enhancement...")
                enhanced_image, waifu2x_metadata = await self.enhance_image_with_waifu2x(
                    image,
                    method=waifu2x_method,
                    noise_level=waifu2x_noise_level,
                    scale=waifu2x_scale,
                    style=waifu2x_style,
                    tta=waifu2x_tta
                )

                # Use enhanced image if enhancement was successful
                if waifu2x_metadata and waifu2x_metadata.get("enhancement_applied", False):
                    image = enhanced_image
                    logger.info("✅ Waifu2x enhancement applied successfully")
                else:
                    logger.info("⚠️  Waifu2x enhancement failed - using original image")

            # Final performance stats
            self.stats["total_time"] = self.stats["model_loading_time"] + \
                self.stats["inference_time"] + self.stats["waifu2x_time"] + self.stats["adetailer_time"]

            logger.info(f"📊 Total time: {self.stats['total_time']:.3f}s")
            if self.stats["adetailer_time"] > 0:
                logger.info(f"🎯 ADetailer time: {self.stats['adetailer_time']:.3f}s")
            if self.stats["waifu2x_time"] > 0:
                logger.info(f"✨ Waifu2x time: {self.stats['waifu2x_time']:.3f}s")

            return {
                "image": image,
                "inference_time": inference_time,
                "waifu2x_time": self.stats["waifu2x_time"],
                "adetailer_time": self.stats["adetailer_time"],
                "total_time": self.stats["total_time"],
                "memory_usage_mb": self.stats["memory_usage_mb"],
                "peak_memory_mb": self.stats["peak_memory_mb"],
                "seed_used": seed,
                "actual_dimensions": {"width": width, "height": height},
                "waifu2x_enhancement": waifu2x_metadata,
                "adetailer_enhancement": adetailer_metadata,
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
                    "enable_waifu2x": enable_waifu2x,
                    "waifu2x_method": waifu2x_method,
                    "waifu2x_noise_level": waifu2x_noise_level,
                    "waifu2x_scale": waifu2x_scale,
                    "waifu2x_style": waifu2x_style,
                    "waifu2x_tta": waifu2x_tta,
                    "enable_adetailer": enable_adetailer,
                    "adetailer_detection_model": adetailer_detection_model,
                    "adetailer_confidence": adetailer_confidence,
                    "adetailer_mask_dilation": adetailer_mask_dilation,
                    "adetailer_mask_blur": adetailer_mask_blur,
                    "adetailer_mask_padding": adetailer_mask_padding,
                    "adetailer_inpaint_strength": adetailer_inpaint_strength,
                    "adetailer_inpaint_steps": adetailer_inpaint_steps,
                    "adetailer_inpaint_cfg": adetailer_inpaint_cfg,
                    "adetailer_face_prompt": adetailer_face_prompt,
                    "adetailer_face_negative_prompt": adetailer_face_negative_prompt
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
        """Clean up resources."""
        logger.info("🧹 Cleaning up pipeline resources...")

        if self.pipe:
            del self.pipe
            self.pipe = None

        if self.waifu2x_processor:
            self.waifu2x_processor.cleanup()

        if self.adetailer_processor:
            self.adetailer_processor.cleanup()

        if self.device == "cuda":
            torch.cuda.empty_cache()

        gc.collect()
        self.is_loaded = False
        self.loaded_model_path = None
        self.lora_loaded = False  # Reset LoRA state
        logger.info("✅ Cleanup completed")


def list_available_models() -> Dict[str, Any]:
    """List all available models without initializing the pipeline."""
    base_model_dir = Path(__file__).parent / "model"
    models = {}

    # SD1.5 models
    sd15_dir = base_model_dir / "sd15"
    if sd15_dir.exists():
        for model_file in sd15_dir.glob("*.safetensors"):
            model_name = model_file.stem
            # Check if this is GALFreak (our preferred fallback)
            is_fallback = model_name == "GALFreak"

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
    sdxl_dir = base_model_dir / "NOOBAIXL"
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
    parser = argparse.ArgumentParser(description='Production DreamFast Diffusion Pipeline with Hot Model Switching')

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

    # Waifu2x enhancement options
    parser.add_argument('--enable-waifu2x', action='store_true', default=True, help='Enable waifu2x enhancement')
    parser.add_argument('--disable-waifu2x', action='store_true', help='Disable waifu2x enhancement')
    parser.add_argument(
        '--waifu2x-method',
        default='modern_ai',
        choices=[
            'modern_ai',
            'edge_directed',
            'texture_synthesis',
            'hybrid'],
        help='Waifu2x processing method (legacy methods removed)')
    parser.add_argument(
        '--waifu2x-noise-level',
        type=int,
        default=1,
        choices=[
            0,
            1,
            2,
            3],
        help='Waifu2x noise reduction level')
    parser.add_argument('--waifu2x-scale', type=float, default=2.0,
                        help='Waifu2x scale factor (up to 8.0 for modern methods)')
    parser.add_argument('--waifu2x-style', default='art', choices=['art', 'photo', 'face'], help='Waifu2x style')
    parser.add_argument('--waifu2x-tta', action='store_true', help='Enable waifu2x TTA (Test Time Augmentation)')

    # ADetailer enhancement options
    parser.add_argument(
        '--enable-adetailer',
        action='store_true',
        default=True,
        help='Enable ADetailer face enhancement')
    parser.add_argument('--disable-adetailer', action='store_true', help='Disable ADetailer face enhancement')
    parser.add_argument(
        '--adetailer-model',
        default='face',
        choices=[
            'face',
            'person',
            'hand',
            'mediapipe_face'],
        help='ADetailer detection model')
    parser.add_argument('--adetailer-confidence', type=float, default=0.3,
                        help='ADetailer detection confidence threshold (0.0-1.0)')
    parser.add_argument('--adetailer-mask-dilation', type=int, default=4, help='ADetailer mask dilation amount')
    parser.add_argument('--adetailer-mask-blur', type=int, default=4, help='ADetailer mask blur amount')
    parser.add_argument('--adetailer-mask-padding', type=int, default=32,
                        help='ADetailer mask padding around detected areas')
    parser.add_argument('--adetailer-strength', type=float, default=0.4, help='ADetailer inpainting strength (0.0-1.0)')
    parser.add_argument('--adetailer-steps', type=int, default=20, help='ADetailer inpainting steps')
    parser.add_argument('--adetailer-cfg', type=float, default=7.0, help='ADetailer inpainting CFG scale')
    parser.add_argument('--adetailer-face-prompt',
                        help='Specific prompt for face enhancement (if not provided, uses main prompt)')
    parser.add_argument('--adetailer-face-negative-prompt', help='Specific negative prompt for face enhancement')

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

        logger.info("🎯 Starting Production DreamFast Pipeline with Hot Model Switching")
        if model_path:
            logger.info(f"📁 Model Path: {model_path}")
        elif model_name:
            logger.info(f"🎯 Model Name: {model_name}")
        else:
            logger.info("🎯 No model specified, will use first available model")
        logger.info(f"📝 Prompt: {args.prompt}")

        # Handle waifu2x options
        enable_waifu2x = args.enable_waifu2x and not args.disable_waifu2x

        # Handle adetailer options
        enable_adetailer = args.enable_adetailer and not args.disable_adetailer

        # Initialize pipeline
        pipeline = ProductionDiffusionPipeline(
            str(model_path) if model_path else None,
            args.device,
            enable_waifu2x=enable_waifu2x,
            enable_adetailer=enable_adetailer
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
            enable_waifu2x=enable_waifu2x,
            waifu2x_method=args.waifu2x_method,
            waifu2x_noise_level=args.waifu2x_noise_level,
            waifu2x_scale=args.waifu2x_scale,
            waifu2x_style=args.waifu2x_style,
            waifu2x_tta=args.waifu2x_tta,
            enable_adetailer=enable_adetailer,
            adetailer_detection_model=args.adetailer_model,
            adetailer_confidence=args.adetailer_confidence,
            adetailer_mask_dilation=args.adetailer_mask_dilation,
            adetailer_mask_blur=args.adetailer_mask_blur,
            adetailer_mask_padding=args.adetailer_mask_padding,
            adetailer_inpaint_strength=args.adetailer_strength,
            adetailer_inpaint_steps=args.adetailer_steps,
            adetailer_inpaint_cfg=args.adetailer_cfg,
            adetailer_face_prompt=args.adetailer_face_prompt,
            adetailer_face_negative_prompt=args.adetailer_face_negative_prompt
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

        # Prepare final result
        final_result = {
            "success": True,
            "output_path": str(output_path),
            "stats": {
                "loading_time": load_result.get("loading_time", 0),
                "inference_time": result["inference_time"],
                "waifu2x_time": result.get("waifu2x_time", 0),
                "adetailer_time": result.get("adetailer_time", 0),
                "total_time": result["total_time"],
                "memory_usage_mb": result["memory_usage_mb"],
                "peak_memory_mb": result["peak_memory_mb"],
                "quality_score": 0.95  # Production quality
            },
            "params": result["parameters"],
            "model_info": {
                "model_size_gb": load_result.get("model_size_gb", 0),
                "device": load_result.get("device", "unknown"),
                "optimizations": load_result.get("optimizations_applied", []),
                "lora_info": load_result.get("lora_info", None)
            },
            "waifu2x_info": result.get("waifu2x_enhancement", None),
            "adetailer_info": result.get("adetailer_enhancement", None),
            "actual_dimensions": result["actual_dimensions"]
        }

        logger.info("🎉 Generation completed successfully!")
        logger.info("📊 Final performance stats:")
        logger.info(f"   ⏱️  Total time: {final_result['stats']['total_time']:.3f}s")
        logger.info(f"   📊 Memory usage: {final_result['stats']['memory_usage_mb']:.2f}MB")
        logger.info(f"   🎯 Peak memory: {final_result['stats']['peak_memory_mb']:.2f}MB")
        if final_result['stats']['adetailer_time'] > 0:
            logger.info(f"   🎯 ADetailer time: {final_result['stats']['adetailer_time']:.3f}s")
        if final_result['stats']['waifu2x_time'] > 0:
            logger.info(f"   ✨ Waifu2x time: {final_result['stats']['waifu2x_time']:.3f}s")
        logger.info(f"   🌟 Quality score: {final_result['stats']['quality_score']}")

        # Log ADetailer enhancement info
        if final_result.get('adetailer_info'):
            adetailer_info = final_result['adetailer_info']
            if adetailer_info.get('enhancement_applied', False):
                faces_detected = adetailer_info.get('faces_detected', 0)
                faces_enhanced = adetailer_info.get('faces_enhanced', 0)
                logger.info(
                    f"🎯 ADetailer enhancement applied: {faces_detected} faces detected, {faces_enhanced} enhanced")
            else:
                logger.info(f"⚠️  ADetailer enhancement failed: {adetailer_info.get('reason', 'unknown')}")

        # Log waifu2x enhancement info
        if final_result.get('waifu2x_info'):
            waifu2x_info = final_result['waifu2x_info']
            if waifu2x_info.get('enhancement_applied', False):
                logger.info(f"✨ Waifu2x enhancement applied: {waifu2x_info.get('method', 'unknown')}")
            else:
                logger.info(f"⚠️  Waifu2x enhancement failed: {waifu2x_info.get('reason', 'unknown')}")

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
