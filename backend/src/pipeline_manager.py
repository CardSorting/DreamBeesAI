#!/usr/bin/env python3
"""
PipelineManager - Shared Pipeline Instance Management
====================================================

Manages shared pipeline instances to eliminate the overhead of creating
new pipeline instances for each task. Provides intelligent caching,
model switching, and resource optimization.
"""

import logging
import threading
import time
from typing import Any, Dict, Optional, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import gc
import torch

logger = logging.getLogger(__name__)

class PipelineState(Enum):
    """Pipeline state enumeration."""
    UNLOADED = "unloaded"
    LOADING = "loading"
    LOADED = "loaded"
    ERROR = "error"

@dataclass
class PipelineInfo:
    """Information about a pipeline instance."""
    model_path: str
    model_name: str
    architecture: str
    state: PipelineState = PipelineState.UNLOADED
    last_used: float = 0.0
    usage_count: int = 0
    memory_usage_mb: float = 0.0
    load_time: float = 0.0
    pipeline_instance: Optional[Any] = None
    error_message: Optional[str] = None

@dataclass
class PipelineManagerConfig:
    """Configuration for the PipelineManager."""
    max_instances: int = 3  # Maximum number of pipeline instances to keep
    cache_timeout: float = 300.0  # 5 minutes
    enable_auto_cleanup: bool = True
    cleanup_interval: float = 60.0  # 1 minute
    memory_threshold_mb: float = 8000.0  # 8GB
    enable_model_warmup: bool = True
    warmup_batch_size: int = 1

class PipelineManager:
    """
    Manages shared pipeline instances for optimal performance.
    
    Features:
    - Shared pipeline instances across tasks
    - Intelligent model switching
    - Memory management and cleanup
    - Usage tracking and optimization
    - Error handling and recovery
    """
    
    def __init__(self, config: Optional[PipelineManagerConfig] = None):
        self.config = config or PipelineManagerConfig()
        self._pipelines: Dict[str, PipelineInfo] = {}
        self._active_pipeline: Optional[str] = None
        self._lock = threading.RLock()
        self._last_cleanup = time.time()
        self._async_bridge = None  # Will be set by the task queue
        
        logger.info(f"🚀 PipelineManager initialized with max {self.config.max_instances} instances")
    
    def set_async_bridge(self, async_bridge):
        """Set the async bridge for pipeline operations."""
        self._async_bridge = async_bridge
    
    def get_pipeline(self, model_name: Optional[str] = None) -> Tuple[Any, PipelineInfo]:
        """
        Get a pipeline instance, loading if necessary.
        
        Args:
            model_name: Name of the model to load (None for default)
            
        Returns:
            Tuple of (pipeline_instance, pipeline_info)
        """
        with self._lock:
            # Determine which model to use
            target_model = model_name or self._get_default_model()
            
            # Check if we already have this pipeline loaded
            if target_model in self._pipelines:
                pipeline_info = self._pipelines[target_model]
                
                if pipeline_info.state == PipelineState.LOADED:
                    # Update usage stats
                    pipeline_info.last_used = time.time()
                    pipeline_info.usage_count += 1
                    self._active_pipeline = target_model
                    
                    logger.debug(f"♻️ Reusing pipeline for {target_model}")
                    return pipeline_info.pipeline_instance, pipeline_info
                
                elif pipeline_info.state == PipelineState.ERROR:
                    # Try to recover from error
                    logger.info(f"🔄 Attempting to recover pipeline for {target_model}")
                    return self._load_pipeline(target_model)
            
            # Load new pipeline
            return self._load_pipeline(target_model)
    
    def _load_pipeline(self, model_name: str) -> Tuple[Any, PipelineInfo]:
        """Load a new pipeline instance."""
        logger.info(f"🔄 Loading pipeline for model: {model_name}")
        
        # Create pipeline info
        pipeline_info = PipelineInfo(
            model_path=self._get_model_path(model_name),
            model_name=model_name,
            architecture=self._get_architecture(model_name),
            state=PipelineState.LOADING,
            last_used=time.time()
        )
        
        try:
            # Import here to avoid circular imports
            from production_pipeline import ProductionDiffusionPipeline
            
            # Create pipeline instance
            pipeline = ProductionDiffusionPipeline()
            pipeline_info.pipeline_instance = pipeline
            
            # Load model using async bridge
            if self._async_bridge:
                start_time = time.time()
                load_result = self._async_bridge.run_async(pipeline.load_model, model_name)
                pipeline_info.load_time = time.time() - start_time
            else:
                # Fallback to direct async call
                import asyncio
                start_time = time.time()
                load_result = asyncio.run(pipeline.load_model(model_name))
                pipeline_info.load_time = time.time() - start_time
            
            # Update pipeline info
            pipeline_info.state = PipelineState.LOADED
            pipeline_info.memory_usage_mb = pipeline.get_memory_usage()
            pipeline_info.usage_count = 1
            
            # Store in cache
            self._pipelines[model_name] = pipeline_info
            self._active_pipeline = model_name
            
            # Cleanup if we have too many instances
            self._cleanup_old_pipelines()
            
            logger.info(f"✅ Pipeline loaded for {model_name} in {pipeline_info.load_time:.2f}s")
            logger.info(f"💾 Memory usage: {pipeline_info.memory_usage_mb:.2f}MB")
            
            return pipeline, pipeline_info
            
        except Exception as e:
            # Handle loading error
            pipeline_info.state = PipelineState.ERROR
            pipeline_info.error_message = str(e)
            
            logger.error(f"❌ Failed to load pipeline for {model_name}: {e}")
            raise
    
    def switch_model(self, model_name: str) -> Tuple[Any, PipelineInfo]:
        """Switch to a different model."""
        with self._lock:
            logger.info(f"🔄 Switching to model: {model_name}")
            
            # Get pipeline for the new model
            pipeline, pipeline_info = self.get_pipeline(model_name)
            
            # If it's a different pipeline instance, switch
            if self._active_pipeline != model_name:
                if self._active_pipeline and self._active_pipeline in self._pipelines:
                    # Mark previous pipeline as inactive
                    prev_info = self._pipelines[self._active_pipeline]
                    logger.debug(f"📝 Previous pipeline {self._active_pipeline} marked inactive")
                
                self._active_pipeline = model_name
                logger.info(f"✅ Switched to {model_name}")
            
            return pipeline, pipeline_info
    
    def _get_default_model(self) -> str:
        """Get the default model name."""
        # Try to find GALFreak first (our preferred fallback)
        if "GALFreak" in self._pipelines:
            return "GALFreak"
        
        # Return first available model
        if self._pipelines:
            return list(self._pipelines.keys())[0]
        
        # Return default
        return "GALFreak"
    
    def _get_model_path(self, model_name: str) -> str:
        """Get the path for a model."""
        base_model_dir = Path(__file__).parent.parent / "model"
        
        # Check different architecture directories
        for arch_dir in ["SD15", "SDXL", "VPRED"]:
            model_path = base_model_dir / arch_dir / f"{model_name}.safetensors"
            if model_path.exists():
                return str(model_path)
        
        raise ValueError(f"Model {model_name} not found")
    
    def _get_architecture(self, model_name: str) -> str:
        """Determine the architecture for a model."""
        base_model_dir = Path(__file__).parent.parent / "model"
        
        if (base_model_dir / "SD15" / f"{model_name}.safetensors").exists():
            return "sd15"
        elif (base_model_dir / "SDXL" / f"{model_name}.safetensors").exists():
            return "sdxl"
        elif (base_model_dir / "VPRED" / f"{model_name}.safetensors").exists():
            return "vpred"
        else:
            return "unknown"
    
    def _cleanup_old_pipelines(self):
        """Cleanup old/unused pipeline instances."""
        if len(self._pipelines) <= self.config.max_instances:
            return
        
        # Sort by last used time (oldest first)
        sorted_pipelines = sorted(
            self._pipelines.items(),
            key=lambda x: x[1].last_used
        )
        
        # Remove oldest pipelines until we're under the limit
        pipelines_to_remove = len(self._pipelines) - self.config.max_instances
        for i in range(pipelines_to_remove):
            model_name, pipeline_info = sorted_pipelines[i]
            
            # Don't remove the active pipeline
            if model_name == self._active_pipeline:
                continue
            
            self._unload_pipeline(model_name)
            logger.info(f"🧹 Cleaned up unused pipeline: {model_name}")
    
    def _unload_pipeline(self, model_name: str):
        """Unload a pipeline instance."""
        if model_name not in self._pipelines:
            return
        
        pipeline_info = self._pipelines[model_name]
        
        # Cleanup pipeline instance
        if pipeline_info.pipeline_instance:
            try:
                pipeline_info.pipeline_instance.cleanup()
            except Exception as e:
                logger.warning(f"⚠️ Error during pipeline cleanup: {e}")
        
        # Remove from cache
        del self._pipelines[model_name]
        
        # Clear GPU cache
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        # Force garbage collection
        gc.collect()
        
        logger.debug(f"🧹 Unloaded pipeline: {model_name}")
    
    def periodic_cleanup(self):
        """Perform periodic cleanup of resources."""
        if not self.config.enable_auto_cleanup:
            return
        
        current_time = time.time()
        if current_time - self._last_cleanup < self.config.cleanup_interval:
            return
        
        with self._lock:
            # Cleanup old pipelines
            pipelines_to_remove = []
            for model_name, pipeline_info in self._pipelines.items():
                # Skip active pipeline
                if model_name == self._active_pipeline:
                    continue
                
                # Check if pipeline is too old
                if current_time - pipeline_info.last_used > self.config.cache_timeout:
                    pipelines_to_remove.append(model_name)
            
            # Remove old pipelines
            for model_name in pipelines_to_remove:
                self._unload_pipeline(model_name)
            
            if pipelines_to_remove:
                logger.info(f"🧹 Periodic cleanup removed {len(pipelines_to_remove)} old pipelines")
            
            self._last_cleanup = current_time
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pipeline manager statistics."""
        with self._lock:
            total_memory = sum(info.memory_usage_mb for info in self._pipelines.values())
            
            return {
                "total_pipelines": len(self._pipelines),
                "active_pipeline": self._active_pipeline,
                "total_memory_mb": total_memory,
                "max_instances": self.config.max_instances,
                "pipelines": {
                    name: {
                        "state": info.state.value,
                        "architecture": info.architecture,
                        "usage_count": info.usage_count,
                        "memory_mb": info.memory_usage_mb,
                        "last_used": info.last_used,
                        "load_time": info.load_time
                    }
                    for name, info in self._pipelines.items()
                }
            }
    
    def cleanup_all(self):
        """Cleanup all pipeline instances."""
        with self._lock:
            logger.info("🧹 Cleaning up all pipelines")
            
            for model_name in list(self._pipelines.keys()):
                self._unload_pipeline(model_name)
            
            self._active_pipeline = None
            logger.info("✅ All pipelines cleaned up")

# Global instance
_pipeline_manager: Optional[PipelineManager] = None

def get_pipeline_manager() -> PipelineManager:
    """Get the global PipelineManager instance."""
    global _pipeline_manager
    if _pipeline_manager is None:
        _pipeline_manager = PipelineManager()
    return _pipeline_manager
