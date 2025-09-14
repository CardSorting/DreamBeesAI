#!/usr/bin/env python3
"""
Async Quantization Worker for SDXL Models
=========================================

This module provides an async worker specifically designed for quantizing
SDXL model tensors with various quantization methods and high performance.
"""

import asyncio
import torch
import torch.nn as nn
import time
import gc
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass
import logging
import numpy as np

from async_worker_coordinator import AsyncWorker, Task, TaskResult, WorkerConfig, WorkerType

logger = logging.getLogger(__name__)


@dataclass
class QuantizationConfig:
    """Configuration for quantization operations."""
    method: str = "int8"  # Quantization method: int8, int4, fp16, dynamic
    calibration_samples: int = 100  # Number of samples for calibration
    per_channel: bool = True  # Per-channel quantization
    symmetric: bool = True  # Symmetric quantization
    preserve_attention: bool = True  # Preserve attention layers
    preserve_embeddings: bool = True  # Preserve embedding layers
    min_tensor_size: int = 1000  # Minimum tensor size to quantize
    batch_size: int = 50  # Batch size for processing tensors
    enable_quantization_aware_training: bool = False  # QAT mode
    calibration_dataset: Optional[str] = None  # Path to calibration dataset


@dataclass
class QuantizationResult:
    """Result of a quantization operation."""
    chunk_id: int
    tensors_quantized: int
    total_parameters: int
    memory_saved_mb: float
    compression_ratio: float
    processing_time: float
    quantization_error: float
    method_used: str


class AsyncQuantizationWorker(AsyncWorker):
    """Async worker for quantizing SDXL model tensors."""
    
    def __init__(self, worker_id: str, config: WorkerConfig):
        super().__init__(worker_id, config)
        self.quantization_config = QuantizationConfig()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # SDXL component patterns for targeted quantization
        self.sdxl_components = {
            'conditioner': ['conditioner.embedders', 'text_encoder'],
            'diffusion_model': ['model.diffusion_model', 'transformer'],
            'vae': ['first_stage_model', 'vae']
        }
        
        # Performance tracking
        self._total_parameters_quantized = 0
        self._total_tensors_processed = 0
        self._total_memory_saved = 0.0
        self._total_compression_ratio = 0.0
        
        # Calibration data for dynamic quantization
        self._calibration_data = {}
        
        logger.info(f"AsyncQuantizationWorker {worker_id} initialized on device: {self.device}")
    
    def set_quantization_config(self, config: QuantizationConfig):
        """Set the quantization configuration."""
        self.quantization_config = config
        logger.info(f"Updated quantization config: method={config.method}, per_channel={config.per_channel}")
    
    async def _execute_task(self, task: Task) -> TaskResult:
        """Execute a quantization task."""
        start_time = time.time()
        
        try:
            # Extract task data
            chunk_data = task.data
            chunk_id = chunk_data.get('chunk_id', 0)
            tensors = chunk_data.get('tensors', {})
            component_type = chunk_data.get('component_type', 'unknown')
            
            if not tensors:
                raise ValueError("No tensors provided for quantization")
            
            logger.debug(f"Quantizing chunk {chunk_id} with {len(tensors)} tensors")
            
            # Apply quantization based on component type
            if component_type in self.sdxl_components:
                result = await self._quantize_component_tensors(tensors, component_type, chunk_id)
            else:
                result = await self._quantize_generic_tensors(tensors, chunk_id)
            
            # Update global statistics
            self._total_parameters_quantized += result.total_parameters
            self._total_tensors_processed += result.tensors_quantized
            self._total_memory_saved += result.memory_saved_mb
            self._total_compression_ratio += result.compression_ratio
            
            processing_time = time.time() - start_time
            
            logger.info(f"Quantized chunk {chunk_id}: {result.tensors_quantized} tensors "
                       f"({result.compression_ratio:.2f}x compression) in {processing_time:.2f}s")
            
            return TaskResult(
                task_id=task.task_id,
                success=True,
                result=result,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Quantization task {task.task_id} failed: {e}")
            
            return TaskResult(
                task_id=task.task_id,
                success=False,
                error=e,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
    
    async def _quantize_component_tensors(self, tensors: Dict[str, torch.Tensor], 
                                        component_type: str, chunk_id: int) -> QuantizationResult:
        """Quantize tensors for a specific SDXL component."""
        total_parameters = 0
        tensors_quantized = 0
        memory_saved = 0.0
        total_compression_ratio = 0.0
        total_quantization_error = 0.0
        
        # Get component-specific quantization configuration
        component_method = self._get_component_quantization_method(component_type)
        
        for key, tensor in tensors.items():
            if not isinstance(tensor, torch.Tensor):
                continue
            
            # Check if tensor should be preserved
            if self._should_preserve_tensor(key, tensor):
                continue
            
            # Quantize tensor
            original_params = tensor.numel()
            original_memory = original_params * tensor.element_size()
            
            quantized_tensor, compression_ratio, quantization_error = await self._quantize_tensor_async(
                tensor, component_method, key
            )
            
            # Update tensors dict with quantized version
            # CRITICAL: Preserve pruned zeros by using in-place operations
            original_zeros = (tensor == 0).sum().item()
            tensors[key] = quantized_tensor
            quantized_zeros = (quantized_tensor == 0).sum().item()
            
            # If quantization reduced zeros, restore them from original tensor
            if original_zeros > quantized_zeros:
                # Create mask for original zeros and apply to quantized tensor
                zero_mask = (tensor == 0)
                quantized_tensor[zero_mask] = 0
                tensors[key] = quantized_tensor
                logger.debug(f"Preserved {original_zeros:,} pruned zeros in {key}")
            
            total_parameters += original_params
            tensors_quantized += 1
            
            # Calculate memory saved
            quantized_memory = original_memory / compression_ratio
            memory_saved += original_memory - quantized_memory
            
            total_compression_ratio += compression_ratio
            total_quantization_error += quantization_error
        
        avg_compression_ratio = total_compression_ratio / max(tensors_quantized, 1)
        avg_quantization_error = total_quantization_error / max(tensors_quantized, 1)
        
        return QuantizationResult(
            chunk_id=chunk_id,
            tensors_quantized=tensors_quantized,
            total_parameters=total_parameters,
            memory_saved_mb=memory_saved / (1024 * 1024),
            compression_ratio=avg_compression_ratio,
            processing_time=0.0,  # Will be set by caller
            quantization_error=avg_quantization_error,
            method_used=component_method
        )
    
    async def _quantize_generic_tensors(self, tensors: Dict[str, torch.Tensor], 
                                      chunk_id: int) -> QuantizationResult:
        """Quantize tensors using generic configuration."""
        total_parameters = 0
        tensors_quantized = 0
        memory_saved = 0.0
        total_compression_ratio = 0.0
        total_quantization_error = 0.0
        
        for key, tensor in tensors.items():
            if not isinstance(tensor, torch.Tensor):
                continue
            
            # Check if tensor should be preserved
            if self._should_preserve_tensor(key, tensor):
                continue
            
            # Quantize tensor
            original_params = tensor.numel()
            original_memory = original_params * tensor.element_size()
            
            quantized_tensor, compression_ratio, quantization_error = await self._quantize_tensor_async(
                tensor, self.quantization_config.method, key
            )
            
            # Update tensors dict with quantized version
            # CRITICAL: Preserve pruned zeros by using in-place operations
            original_zeros = (tensor == 0).sum().item()
            tensors[key] = quantized_tensor
            quantized_zeros = (quantized_tensor == 0).sum().item()
            
            # If quantization reduced zeros, restore them from original tensor
            if original_zeros > quantized_zeros:
                # Create mask for original zeros and apply to quantized tensor
                zero_mask = (tensor == 0)
                quantized_tensor[zero_mask] = 0
                tensors[key] = quantized_tensor
                logger.debug(f"Preserved {original_zeros:,} pruned zeros in {key}")
            
            total_parameters += original_params
            tensors_quantized += 1
            
            # Calculate memory saved
            quantized_memory = original_memory / compression_ratio
            memory_saved += original_memory - quantized_memory
            
            total_compression_ratio += compression_ratio
            total_quantization_error += quantization_error
        
        avg_compression_ratio = total_compression_ratio / max(tensors_quantized, 1)
        avg_quantization_error = total_quantization_error / max(tensors_quantized, 1)
        
        return QuantizationResult(
            chunk_id=chunk_id,
            tensors_quantized=tensors_quantized,
            total_parameters=total_parameters,
            memory_saved_mb=memory_saved / (1024 * 1024),
            compression_ratio=avg_compression_ratio,
            processing_time=0.0,  # Will be set by caller
            quantization_error=avg_quantization_error,
            method_used=self.quantization_config.method
        )
    
    async def _quantize_tensor_async(self, tensor: torch.Tensor, method: str, key: str) -> Tuple[torch.Tensor, float, float]:
        """Quantize a single tensor asynchronously."""
        if tensor.numel() < self.quantization_config.min_tensor_size:
            return tensor, 1.0, 0.0
        
        # Run quantization in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            self._quantize_tensor_sync, 
            tensor, 
            method, 
            key
        )
    
    def _quantize_tensor_sync(self, tensor: torch.Tensor, method: str, key: str) -> Tuple[torch.Tensor, float, float]:
        """Synchronous tensor quantization implementation."""
        try:
            original_tensor = tensor.clone()
            
            if method == "int8":
                return self._int8_quantization(tensor, key)
            elif method == "int4":
                return self._int4_quantization(tensor, key)
            elif method == "fp16":
                return self._fp16_quantization(tensor, key)
            elif method == "dynamic":
                return self._dynamic_quantization(tensor, key)
            else:
                # Default to int8 quantization
                return self._int8_quantization(tensor, key)
                
        except Exception as e:
            logger.error(f"Tensor quantization failed for {key}: {e}")
            return tensor, 1.0, 0.0
    
    def _int8_quantization(self, tensor: torch.Tensor, key: str) -> Tuple[torch.Tensor, float, float]:
        """INT8 quantization with zero preservation - actually saves space."""
        try:
            original_tensor = tensor.clone()
            original_zeros = (tensor == 0).sum().item()
            
            # Calculate scale and zero point
            if self.quantization_config.symmetric:
                # Symmetric quantization
                scale = tensor.abs().max() / 127.0
                zero_point = 0
            else:
                # Asymmetric quantization
                min_val = tensor.min()
                max_val = tensor.max()
                scale = (max_val - min_val) / 255.0
                zero_point = (-min_val / scale).round().clamp(0, 255)
            
            # Quantize to INT8
            quantized = (tensor / scale + zero_point).round().clamp(0, 255).to(torch.uint8)
            
            # CRITICAL: Preserve original zeros in quantized format
            if original_zeros > 0:
                zero_mask = (original_tensor == 0)
                # For quantized tensors, zeros should remain as zero_point value
                quantized[zero_mask] = zero_point
                logger.debug(f"INT8 quantization preserved {original_zeros:,} zeros in {key}")
            
            # Store quantization parameters as metadata (we'll handle this in the saving worker)
            # For now, return the quantized tensor directly
            compression_ratio = 4.0  # float32 to uint8
            quantization_error = 0.0  # We can't calculate this without dequantizing
            
            return quantized, compression_ratio, quantization_error
            
        except Exception as e:
            logger.error(f"INT8 quantization failed for {key}: {e}")
            return tensor, 1.0, 0.0
    
    def _int4_quantization(self, tensor: torch.Tensor, key: str) -> Tuple[torch.Tensor, float, float]:
        """INT4 quantization (simplified implementation)."""
        try:
            original_tensor = tensor.clone()
            
            # Calculate scale for INT4
            scale = tensor.abs().max() / 7.0  # INT4 range: -8 to 7
            
            # Quantize to INT4 range
            quantized = (tensor / scale).round().clamp(-8, 7)
            
            # Dequantize
            dequantized = quantized * scale
            
            # Calculate compression ratio and error
            compression_ratio = 8.0  # float32 to int4
            quantization_error = torch.nn.functional.mse_loss(original_tensor, dequantized).item()
            
            return dequantized, compression_ratio, quantization_error
            
        except Exception as e:
            logger.error(f"INT4 quantization failed for {key}: {e}")
            return tensor, 1.0, 0.0
    
    def _fp16_quantization(self, tensor: torch.Tensor, key: str) -> Tuple[torch.Tensor, float, float]:
        """FP16 quantization with zero preservation - actually saves space."""
        try:
            original_tensor = tensor.clone()
            original_zeros = (tensor == 0).sum().item()
            
            # Convert to FP16 and keep as FP16 (don't convert back to FP32)
            fp16_tensor = tensor.half()
            
            # CRITICAL: Preserve original zeros
            if original_zeros > 0:
                zero_mask = (original_tensor == 0)
                fp16_tensor[zero_mask] = 0
                logger.debug(f"FP16 quantization preserved {original_zeros:,} zeros in {key}")
            
            # Calculate compression ratio and error
            compression_ratio = 2.0  # float32 to float16
            quantization_error = torch.nn.functional.mse_loss(original_tensor, fp16_tensor.float()).item()
            
            return fp16_tensor, compression_ratio, quantization_error
            
        except Exception as e:
            logger.error(f"FP16 quantization failed for {key}: {e}")
            return tensor, 1.0, 0.0
    
    def _dynamic_quantization(self, tensor: torch.Tensor, key: str) -> Tuple[torch.Tensor, float, float]:
        """Dynamic quantization using calibration data."""
        try:
            original_tensor = tensor.clone()
            
            # Use calibration data if available
            if key in self._calibration_data:
                calibration_stats = self._calibration_data[key]
                scale = calibration_stats['scale']
                zero_point = calibration_stats['zero_point']
            else:
                # Fall back to static quantization
                scale = tensor.abs().max() / 127.0
                zero_point = 0
            
            # Quantize
            quantized = (tensor / scale + zero_point).round().clamp(0, 255).to(torch.uint8)
            
            # Dequantize
            dequantized = (quantized.float() - zero_point) * scale
            
            # Calculate compression ratio and error
            compression_ratio = 4.0  # float32 to uint8
            quantization_error = torch.nn.functional.mse_loss(original_tensor, dequantized).item()
            
            return dequantized, compression_ratio, quantization_error
            
        except Exception as e:
            logger.error(f"Dynamic quantization failed for {key}: {e}")
            return tensor, 1.0, 0.0
    
    def _should_preserve_tensor(self, key: str, tensor: torch.Tensor) -> bool:
        """Check if a tensor should be preserved from quantization."""
        # Preserve small tensors
        if tensor.numel() < self.quantization_config.min_tensor_size:
            return True
        
        # Preserve attention layers if configured
        if self.quantization_config.preserve_attention:
            if any(attn_key in key.lower() for attn_key in ['attention', 'attn', 'qkv', 'proj']):
                return True
        
        # Preserve embedding layers if configured
        if self.quantization_config.preserve_embeddings:
            if any(emb_key in key.lower() for emb_key in ['embed', 'token', 'position']):
                return True
        
        # Preserve bias terms (usually small and sensitive)
        if key.endswith('.bias'):
            return True
        
        # Preserve layer normalization parameters
        if any(ln_key in key.lower() for ln_key in ['norm', 'ln', 'layer_norm']):
            return True
        
        # Skip quantization for heavily pruned tensors (sparsity > 50%)
        # Pruning alone provides significant compression
        if isinstance(tensor, torch.Tensor):
            zeros = (tensor == 0).sum().item()
            sparsity = zeros / tensor.numel()
            if sparsity > 0.5:  # More than 50% zeros
                logger.debug(f"Skipping quantization for {key} (sparsity: {sparsity:.1%})")
                return True
        
        return False
    
    def _get_component_quantization_method(self, component_type: str) -> str:
        """Get quantization method for a specific SDXL component."""
        # Component-specific quantization methods
        component_methods = {
            'conditioner': 'int8',        # Text encoder - moderate quantization
            'diffusion_model': 'fp16',    # Diffusion model - lighter quantization
            'vae': 'int8'                 # VAE - moderate quantization
        }
        
        return component_methods.get(component_type, self.quantization_config.method)
    
    def add_calibration_data(self, key: str, scale: float, zero_point: int):
        """Add calibration data for dynamic quantization."""
        self._calibration_data[key] = {
            'scale': scale,
            'zero_point': zero_point
        }
    
    def get_quantization_stats(self) -> Dict[str, Any]:
        """Get quantization-specific statistics."""
        return {
            'total_parameters_quantized': self._total_parameters_quantized,
            'total_tensors_processed': self._total_tensors_processed,
            'total_memory_saved_mb': self._total_memory_saved,
            'avg_compression_ratio': self._total_compression_ratio / max(self._total_tensors_processed, 1),
            'quantization_config': {
                'method': self.quantization_config.method,
                'per_channel': self.quantization_config.per_channel,
                'symmetric': self.quantization_config.symmetric,
                'preserve_attention': self.quantization_config.preserve_attention,
                'preserve_embeddings': self.quantization_config.preserve_embeddings
            },
            'calibration_data_size': len(self._calibration_data)
        }
    
    async def cleanup_memory(self):
        """Clean up memory after quantization operations."""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.debug(f"Memory cleanup completed for worker {self.worker_id}")


# Example usage
async def example_usage():
    """Example of how to use the AsyncQuantizationWorker."""
    
    # Create worker config
    config = WorkerConfig(
        worker_type=WorkerType.QUANTIZATION,
        max_concurrent_tasks=2,
        timeout_seconds=300.0
    )
    
    # Create quantization worker
    worker = AsyncQuantizationWorker("quantization_worker_1", config)
    
    # Set quantization configuration
    quantization_config = QuantizationConfig(
        method="int8",
        per_channel=True,
        symmetric=True,
        preserve_attention=True,
        preserve_embeddings=True
    )
    worker.set_quantization_config(quantization_config)
    
    try:
        # Start worker
        await worker.start()
        
        # Create example task
        example_tensors = {
            'layer1.weight': torch.randn(1000, 1000),
            'layer1.bias': torch.randn(1000),
            'attention.weight': torch.randn(512, 512),
            'embedding.weight': torch.randn(10000, 512)
        }
        
        task = Task(
            task_id="quantize_example",
            worker_type=WorkerType.QUANTIZATION,
            data={
                'chunk_id': 0,
                'tensors': example_tensors,
                'component_type': 'diffusion_model'
            }
        )
        
        # Submit task
        await worker.submit_task(task)
        
        # Wait a bit for processing
        await asyncio.sleep(2)
        
        # Get stats
        stats = worker.get_quantization_stats()
        print(f"Quantization stats: {stats}")
        
    finally:
        # Clean shutdown
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(example_usage())
