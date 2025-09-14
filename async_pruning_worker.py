#!/usr/bin/env python3
"""
Async Pruning Worker for SDXL Models
====================================

This module provides an async worker specifically designed for pruning
SDXL model tensors with high performance and memory efficiency.
"""

import asyncio
import torch
import torch.nn as nn
import time
import gc
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
import logging
import numpy as np

from async_worker_coordinator import AsyncWorker, Task, TaskResult, WorkerConfig, WorkerType

logger = logging.getLogger(__name__)


@dataclass
class PruningConfig:
    """Configuration for pruning operations."""
    sparsity: float = 0.1  # Target sparsity (10% by default)
    method: str = "magnitude"  # Pruning method: magnitude, gradient, random
    preserve_attention: bool = True  # Preserve attention layers
    preserve_embeddings: bool = True  # Preserve embedding layers
    min_tensor_size: int = 100  # Minimum tensor size to prune
    batch_size: int = 50  # Batch size for processing tensors
    enable_structured_pruning: bool = False  # Enable structured pruning
    structured_ratio: float = 0.1  # Ratio for structured pruning
    large_tensor_threshold: int = 1_000_000  # Threshold for large tensor handling
    very_large_tensor_threshold: int = 100_000_000  # Threshold for very large tensor handling
    sampling_ratio: float = 0.1  # Ratio of tensor to sample for very large tensors
    chunk_size: int = 1_000_000  # Chunk size for processing large tensors
    enable_parallel_processing: bool = True  # Enable parallel tensor processing
    max_parallel_tensors: int = 4  # Maximum number of tensors to process in parallel
    use_memory_mapping: bool = False  # Use memory mapping for very large tensors
    cache_thresholds: bool = True  # Cache computed thresholds for similar tensors
    adaptive_chunk_size: bool = True  # Dynamically adjust chunk size based on available memory


@dataclass
class PruningResult:
    """Result of a pruning operation."""
    chunk_id: int
    tensors_pruned: int
    total_parameters: int
    parameters_pruned: int
    sparsity_achieved: float
    processing_time: float
    memory_saved_mb: float


class AsyncPruningWorker(AsyncWorker):
    """Async worker for pruning SDXL model tensors."""
    
    def __init__(self, worker_id: str, config: WorkerConfig):
        super().__init__(worker_id, config)
        self.pruning_config = PruningConfig()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # SDXL component patterns for targeted pruning
        self.sdxl_components = {
            'conditioner': ['conditioner.embedders', 'text_encoder'],
            'diffusion_model': ['model.diffusion_model', 'transformer'],
            'vae': ['first_stage_model', 'vae']
        }
        
        # Performance tracking
        self._total_parameters_pruned = 0
        self._total_tensors_processed = 0
        self._total_memory_saved = 0.0
        
        # Caching for performance optimization
        self._threshold_cache = {} if self.pruning_config.cache_thresholds else None
        self._tensor_stats_cache = {}
        
        # Parallel processing
        self._semaphore = asyncio.Semaphore(self.pruning_config.max_parallel_tensors) if self.pruning_config.enable_parallel_processing else None
        
        # Memory management
        self._available_memory = self._get_available_memory()
        
        logger.info(f"AsyncPruningWorker {worker_id} initialized on device: {self.device}")
        if self.pruning_config.enable_parallel_processing:
            logger.info(f"Parallel processing enabled with max {self.pruning_config.max_parallel_tensors} concurrent tensors")
    
    def set_pruning_config(self, config: PruningConfig):
        """Set the pruning configuration."""
        self.pruning_config = config
        # Update semaphore if parallel processing settings changed
        if self.pruning_config.enable_parallel_processing and self._semaphore is None:
            self._semaphore = asyncio.Semaphore(self.pruning_config.max_parallel_tensors)
        elif not self.pruning_config.enable_parallel_processing and self._semaphore is not None:
            self._semaphore = None
        
        # Update cache settings
        if self.pruning_config.cache_thresholds and self._threshold_cache is None:
            self._threshold_cache = {}
        elif not self.pruning_config.cache_thresholds and self._threshold_cache is not None:
            self._threshold_cache = None
            
        logger.info(f"Updated pruning config: sparsity={config.sparsity:.1%}, method={config.method}")
    
    def _get_available_memory(self) -> int:
        """Get available memory in bytes."""
        try:
            if torch.cuda.is_available():
                return torch.cuda.get_device_properties(0).total_memory - torch.cuda.memory_allocated()
            else:
                import psutil
                return psutil.virtual_memory().available
        except Exception:
            return 8 * 1024 * 1024 * 1024  # Default to 8GB if detection fails
    
    def _get_cache_key(self, tensor: torch.Tensor, sparsity: float, method: str) -> str:
        """Generate cache key for tensor pruning parameters."""
        return f"{tensor.shape}_{tensor.dtype}_{sparsity}_{method}_{tensor.numel()}"
    
    def _get_adaptive_chunk_size(self, tensor_size: int) -> int:
        """Get adaptive chunk size based on available memory and tensor size."""
        if not self.pruning_config.adaptive_chunk_size:
            return self.pruning_config.chunk_size
        
        # Estimate memory needed for processing (tensor + overhead)
        estimated_memory = tensor_size * 4 * 2  # float32 + overhead
        available_memory = self._available_memory * 0.8  # Use 80% of available memory
        
        if estimated_memory < available_memory:
            return min(tensor_size, self.pruning_config.chunk_size)
        else:
            # Reduce chunk size to fit in available memory
            return min(int(available_memory / (4 * 2)), self.pruning_config.chunk_size)
    
    async def _execute_task(self, task: Task) -> TaskResult:
        """Execute a pruning task."""
        start_time = time.time()
        
        try:
            # Extract task data
            chunk_data = task.data
            chunk_id = chunk_data.get('chunk_id', 0)
            tensors = chunk_data.get('tensors', {})
            component_type = chunk_data.get('component_type', 'unknown')
            
            if not tensors:
                raise ValueError("No tensors provided for pruning")
            
            logger.debug(f"Pruning chunk {chunk_id} with {len(tensors)} tensors")
            
            # Apply pruning based on component type
            if component_type in self.sdxl_components:
                result = await self._prune_component_tensors(tensors, component_type, chunk_id)
            else:
                result = await self._prune_generic_tensors(tensors, chunk_id)
            
            # Update global statistics
            self._total_parameters_pruned += result.parameters_pruned
            self._total_tensors_processed += result.tensors_pruned
            self._total_memory_saved += result.memory_saved_mb
            
            processing_time = time.time() - start_time
            
            logger.info(f"Pruned chunk {chunk_id}: {result.parameters_pruned:,} parameters "
                       f"({result.sparsity_achieved:.1%} sparsity) in {processing_time:.2f}s")
            
            return TaskResult(
                task_id=task.task_id,
                success=True,
                result=result,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Pruning task {task.task_id} failed: {e}")
            
            return TaskResult(
                task_id=task.task_id,
                success=False,
                error=e,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
    
    async def _prune_component_tensors(self, tensors: Dict[str, torch.Tensor], 
                                     component_type: str, chunk_id: int) -> PruningResult:
        """Prune tensors for a specific SDXL component."""
        total_parameters = 0
        parameters_pruned = 0
        tensors_pruned = 0
        memory_saved = 0.0
        
        # Get component-specific pruning configuration
        component_sparsity = self._get_component_sparsity(component_type)
        
        # Filter tensors that need pruning
        tensors_to_prune = []
        for key, tensor in tensors.items():
            if not isinstance(tensor, torch.Tensor):
                continue
            if not self._should_preserve_tensor(key, tensor):
                tensors_to_prune.append((key, tensor))
        
        if not tensors_to_prune:
            return PruningResult(
                chunk_id=chunk_id,
                tensors_pruned=0,
                total_parameters=0,
                parameters_pruned=0,
                sparsity_achieved=0.0,
                processing_time=0.0,
                memory_saved_mb=0.0
            )
        
        # Process tensors in parallel if enabled
        if self.pruning_config.enable_parallel_processing and len(tensors_to_prune) > 1:
            results = await self._prune_tensors_parallel(tensors_to_prune, component_sparsity)
        else:
            # Process tensors sequentially
            results = []
            for key, tensor in tensors_to_prune:
                original_params = tensor.numel()
                pruned_params = await self._prune_tensor_async(tensor, component_sparsity, key)
                results.append((original_params, pruned_params, tensor.element_size()))
        
        # Aggregate results
        for original_params, pruned_params, element_size in results:
            total_parameters += original_params
            parameters_pruned += pruned_params
            tensors_pruned += 1
            memory_saved += pruned_params * element_size / (1024 * 1024)
        
        sparsity_achieved = parameters_pruned / max(total_parameters, 1)
        
        return PruningResult(
            chunk_id=chunk_id,
            tensors_pruned=tensors_pruned,
            total_parameters=total_parameters,
            parameters_pruned=parameters_pruned,
            sparsity_achieved=sparsity_achieved,
            processing_time=0.0,  # Will be set by caller
            memory_saved_mb=memory_saved
        )
    
    async def _prune_generic_tensors(self, tensors: Dict[str, torch.Tensor], 
                                   chunk_id: int) -> PruningResult:
        """Prune tensors using generic configuration."""
        total_parameters = 0
        parameters_pruned = 0
        tensors_pruned = 0
        memory_saved = 0.0
        
        for key, tensor in tensors.items():
            if not isinstance(tensor, torch.Tensor):
                continue
            
            # Check if tensor should be preserved
            if self._should_preserve_tensor(key, tensor):
                continue
            
            # Prune tensor
            original_params = tensor.numel()
            pruned_params = await self._prune_tensor_async(tensor, self.pruning_config.sparsity, key)
            
            total_parameters += original_params
            parameters_pruned += pruned_params
            tensors_pruned += 1
            
            # Calculate memory saved
            memory_saved += pruned_params * tensor.element_size() / (1024 * 1024)
        
        sparsity_achieved = parameters_pruned / max(total_parameters, 1)
        
        return PruningResult(
            chunk_id=chunk_id,
            tensors_pruned=tensors_pruned,
            total_parameters=total_parameters,
            parameters_pruned=parameters_pruned,
            sparsity_achieved=sparsity_achieved,
            processing_time=0.0,  # Will be set by caller
            memory_saved_mb=memory_saved
        )
    
    async def _prune_tensors_parallel(self, tensors_to_prune: List[Tuple[str, torch.Tensor]], 
                                    sparsity: float) -> List[Tuple[int, int, int]]:
        """Prune multiple tensors in parallel."""
        async def prune_single_tensor(key_tensor_pair):
            key, tensor = key_tensor_pair
            if self._semaphore:
                async with self._semaphore:
                    original_params = tensor.numel()
                    pruned_params = await self._prune_tensor_async(tensor, sparsity, key)
                    return (original_params, pruned_params, tensor.element_size())
            else:
                original_params = tensor.numel()
                pruned_params = await self._prune_tensor_async(tensor, sparsity, key)
                return (original_params, pruned_params, tensor.element_size())
        
        # Create tasks for parallel execution
        tasks = [prune_single_tensor(pair) for pair in tensors_to_prune]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and return valid results
        valid_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Parallel pruning failed for tensor {i}: {result}")
                # Return zero result for failed tensors
                key, tensor = tensors_to_prune[i]
                valid_results.append((tensor.numel(), 0, tensor.element_size()))
            else:
                valid_results.append(result)
        
        return valid_results

    async def _prune_tensor_async(self, tensor: torch.Tensor, sparsity: float, key: str) -> int:
        """Prune a single tensor asynchronously."""
        if sparsity <= 0 or tensor.numel() < self.pruning_config.min_tensor_size:
            return 0
        
        # Run pruning in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            self._prune_tensor_sync, 
            tensor, 
            sparsity, 
            key
        )
    
    def _prune_tensor_sync(self, tensor: torch.Tensor, sparsity: float, key: str) -> int:
        """Synchronous tensor pruning implementation."""
        try:
            original_count = tensor.numel()
            num_prune = int(original_count * sparsity)
            
            if num_prune <= 0:
                return 0
            
            # Choose pruning method
            if self.pruning_config.method == "magnitude":
                return self._magnitude_pruning(tensor, num_prune, key)
            elif self.pruning_config.method == "gradient":
                return self._gradient_pruning(tensor, num_prune, key)
            elif self.pruning_config.method == "random":
                return self._random_pruning(tensor, num_prune, key)
            else:
                # Default to magnitude pruning
                return self._magnitude_pruning(tensor, num_prune, key)
                
        except Exception as e:
            logger.error(f"Tensor pruning failed for {key}: {e}")
            return 0
    
    def _magnitude_pruning(self, tensor: torch.Tensor, num_prune: int, key: str) -> int:
        """Magnitude-based pruning with caching and adaptive processing."""
        try:
            # Ensure tensor has compatible dtype
            tensor_float = self._ensure_compatible_dtype(tensor, key)
            if tensor_float is None:
                return 0
            
            flat_tensor = tensor_float.view(-1)
            total_elements = tensor.numel()
            
            # Check cache first if enabled
            cache_key = None
            if self._threshold_cache is not None:
                cache_key = self._get_cache_key(tensor, num_prune / total_elements, self.pruning_config.method)
                if cache_key in self._threshold_cache:
                    threshold = self._threshold_cache[cache_key]
                    logger.debug(f"Using cached threshold for {key}")
                else:
                    threshold = self._compute_threshold_adaptive(flat_tensor, num_prune, key, total_elements)
                    self._threshold_cache[cache_key] = threshold
            else:
                threshold = self._compute_threshold_adaptive(flat_tensor, num_prune, key, total_elements)
            
            # Apply pruning mask to original tensor
            mask = flat_tensor.abs() > threshold
            # Reshape mask to match original tensor shape
            mask_reshaped = mask.view(tensor.shape)
            tensor[~mask_reshaped] = 0
            
            return num_prune
            
        except Exception as e:
            logger.error(f"Magnitude pruning failed for {key}: {e}")
            return 0
    
    def _compute_threshold_adaptive(self, flat_tensor: torch.Tensor, num_prune: int, key: str, total_elements: int) -> torch.Tensor:
        """Compute threshold using adaptive strategy based on tensor size and available memory."""
        # Get adaptive chunk size
        adaptive_chunk_size = self._get_adaptive_chunk_size(total_elements)
        
        # Choose strategy based on tensor size and available memory
        if total_elements > self.pruning_config.very_large_tensor_threshold:
            # Use sampling-based approach for extremely large tensors
            return self._compute_threshold_sampling(flat_tensor, num_prune, key)
        elif total_elements > self.pruning_config.large_tensor_threshold:
            # Use chunked quantile computation with adaptive chunk size
            return self._compute_threshold_chunked_adaptive(flat_tensor, num_prune, key, adaptive_chunk_size)
        else:
            # Use topk for smaller tensors (most precise)
            return torch.topk(flat_tensor.abs(), num_prune, largest=False)[0][-1]
    
    def _compute_threshold_sampling(self, flat_tensor: torch.Tensor, num_prune: int, key: str) -> torch.Tensor:
        """Compute pruning threshold using sampling for very large tensors."""
        try:
            total_elements = flat_tensor.numel()
            # Sample a representative subset of the tensor
            sample_size = min(
                int(total_elements * self.pruning_config.sampling_ratio),
                10_000_000  # Cap at 10M elements
            )
            
            # Use random sampling to get a representative subset
            sample_indices = torch.randperm(total_elements)[:sample_size]
            sample_values = flat_tensor.abs()[sample_indices]
            
            # Compute quantile on the sample
            quantile_value = num_prune / total_elements
            threshold = torch.quantile(sample_values.to(torch.float32), quantile_value)
            
            logger.debug(f"Sampling threshold computed for {key}: {threshold:.6f}")
            
            return threshold
            
        except Exception as e:
            logger.warning(f"Sampling-based threshold computation failed for {key}: {e}, falling back to chunked approach")
            return self._compute_threshold_chunked(flat_tensor, num_prune, key)
    
    def _compute_threshold_chunked(self, flat_tensor: torch.Tensor, num_prune: int, key: str) -> torch.Tensor:
        """Compute pruning threshold using chunked processing for large tensors."""
        try:
            total_elements = flat_tensor.numel()
            chunk_size = self.pruning_config.chunk_size
            quantile_value = num_prune / total_elements
            
            # Use streaming quantile computation to avoid memory issues
            # Instead of concatenating all chunks, compute quantile incrementally
            threshold = self._compute_streaming_quantile(flat_tensor, quantile_value, chunk_size, key)
            
            logger.debug(f"Chunked threshold computed for {key}: {threshold:.6f}")
            
            return threshold
            
        except Exception as e:
            logger.warning(f"Chunked threshold computation failed for {key}: {e}, falling back to topk")
            # Fallback to topk for the smallest elements
            return torch.topk(flat_tensor.abs(), num_prune, largest=False)[0][-1]
    
    def _compute_threshold_chunked_adaptive(self, flat_tensor: torch.Tensor, num_prune: int, key: str, chunk_size: int) -> torch.Tensor:
        """Compute pruning threshold using adaptive chunked processing."""
        try:
            total_elements = flat_tensor.numel()
            quantile_value = num_prune / total_elements
            
            # Use adaptive streaming quantile computation
            threshold = self._compute_streaming_quantile(flat_tensor, quantile_value, chunk_size, key)
            
            logger.debug(f"Adaptive chunked threshold computed for {key}: {threshold:.6f} (chunk_size: {chunk_size:,})")
            
            return threshold
            
        except Exception as e:
            logger.warning(f"Adaptive chunked threshold computation failed for {key}: {e}, falling back to topk")
            # Fallback to topk for the smallest elements
            return torch.topk(flat_tensor.abs(), num_prune, largest=False)[0][-1]
    
    def _compute_streaming_quantile(self, flat_tensor: torch.Tensor, quantile_value: float, chunk_size: int, key: str) -> torch.Tensor:
        """Compute quantile using streaming approach to avoid memory issues."""
        total_elements = flat_tensor.numel()
        
        # For very large tensors, use a more memory-efficient approach
        if total_elements > 50_000_000:  # 50M elements
            # Use histogram-based approximation for extremely large tensors
            return self._compute_histogram_quantile(flat_tensor, quantile_value, key)
        
        # Use sampling within chunks for better memory efficiency
        sample_size_per_chunk = min(100_000, chunk_size // 10)  # Sample 10% of each chunk, max 100k
        all_samples = []
        
        for i in range(0, total_elements, chunk_size):
            end_idx = min(i + chunk_size, total_elements)
            chunk = flat_tensor[i:end_idx].abs()
            
            # Sample from chunk if it's large enough
            if chunk.numel() > sample_size_per_chunk:
                # Use systematic sampling for better distribution
                step = chunk.numel() // sample_size_per_chunk
                sample_indices = torch.arange(0, chunk.numel(), step)[:sample_size_per_chunk]
                chunk_sample = chunk[sample_indices]
            else:
                chunk_sample = chunk
            
            all_samples.append(chunk_sample.to(torch.float32))
        
        # Combine samples and compute quantile
        combined_samples = torch.cat(all_samples, dim=0)
        threshold = torch.quantile(combined_samples, quantile_value)
        
        # Clean up
        del all_samples, combined_samples
        
        return threshold
    
    def _compute_histogram_quantile(self, flat_tensor: torch.Tensor, quantile_value: float, key: str) -> torch.Tensor:
        """Compute quantile using histogram approximation for extremely large tensors."""
        try:
            # Get tensor statistics
            tensor_abs = flat_tensor.abs()
            min_val = tensor_abs.min().item()
            max_val = tensor_abs.max().item()
            
            # Create histogram with reasonable number of bins
            num_bins = min(10000, int((max_val - min_val) / 1e-6) + 1)
            if num_bins < 100:
                num_bins = 100
            
            # Compute histogram
            hist, bin_edges = torch.histogram(tensor_abs.to(torch.float32), bins=num_bins, range=(min_val, max_val))
            
            # Find quantile in histogram
            cumsum = torch.cumsum(hist, dim=0)
            total_count = cumsum[-1].item()
            target_count = quantile_value * total_count
            
            # Find the bin containing the quantile
            quantile_bin = torch.searchsorted(cumsum, target_count).item()
            quantile_bin = min(quantile_bin, len(bin_edges) - 2)
            
            # Interpolate within the bin
            bin_start = bin_edges[quantile_bin].item()
            bin_end = bin_edges[quantile_bin + 1].item()
            
            if quantile_bin > 0:
                prev_count = cumsum[quantile_bin - 1].item()
                bin_count = hist[quantile_bin].item()
                if bin_count > 0:
                    # Linear interpolation within the bin
                    ratio = (target_count - prev_count) / bin_count
                    threshold = bin_start + ratio * (bin_end - bin_start)
                else:
                    threshold = bin_start
            else:
                threshold = bin_start
            
            logger.debug(f"Histogram quantile computed for {key}: {threshold:.6f} (bins: {num_bins})")
            
            return torch.tensor(threshold, dtype=torch.float32)
            
        except Exception as e:
            logger.warning(f"Histogram quantile computation failed for {key}: {e}, falling back to sampling")
            # Fallback to sampling approach
            sample_size = min(1_000_000, flat_tensor.numel() // 100)
            sample_indices = torch.randperm(flat_tensor.numel())[:sample_size]
            sample_values = flat_tensor.abs()[sample_indices]
            return torch.quantile(sample_values.to(torch.float32), quantile_value)

    def _gradient_pruning(self, tensor: torch.Tensor, num_prune: int, key: str) -> int:
        """Gradient-based pruning (placeholder - requires gradients)."""
        # For now, fall back to magnitude pruning
        # In a real implementation, this would use gradient information
        logger.warning(f"Gradient pruning not implemented for {key}, using magnitude pruning")
        return self._magnitude_pruning(tensor, num_prune, key)
    
    def _random_pruning(self, tensor: torch.Tensor, num_prune: int, key: str) -> int:
        """Random pruning."""
        try:
            # Ensure tensor has compatible dtype
            tensor_float = self._ensure_compatible_dtype(tensor, key)
            if tensor_float is None:
                return 0
            
            flat_tensor = tensor_float.view(-1)
            
            # Generate random indices to prune
            indices = torch.randperm(flat_tensor.numel())[:num_prune]
            flat_tensor[indices] = 0
            
            return num_prune
            
        except Exception as e:
            logger.error(f"Random pruning failed for {key}: {e}")
            return 0
    
    def _ensure_compatible_dtype(self, tensor: torch.Tensor, key: str) -> Optional[torch.Tensor]:
        """Ensure tensor has a dtype compatible with pruning operations."""
        try:
            # Skip integer tensors entirely
            if tensor.dtype in [torch.int8, torch.int16, torch.int32, torch.int64, torch.uint8]:
                logger.debug(f"Skipping integer tensor {key} (dtype: {tensor.dtype})")
                return None
            
            # Ensure tensor is in a compatible dtype for quantile operations
            # torch.quantile() requires float32 or float64
            if tensor.dtype == torch.float16:
                tensor_float = tensor.float()  # Convert float16 to float32
            elif tensor.dtype in [torch.float32, torch.float64]:
                tensor_float = tensor
            else:
                # Convert any other dtype to float32
                tensor_float = tensor.float()
            
            # Double-check that we have a compatible dtype
            if tensor_float.dtype not in [torch.float32, torch.float64]:
                logger.warning(f"Tensor {key} still has incompatible dtype {tensor_float.dtype} after conversion, skipping")
                return None
            
            return tensor_float
            
        except Exception as e:
            logger.error(f"Dtype conversion failed for {key}: {e}")
            return None
    
    def _should_preserve_tensor(self, key: str, tensor: torch.Tensor) -> bool:
        """Check if a tensor should be preserved from pruning."""
        # Preserve small tensors
        if tensor.numel() < self.pruning_config.min_tensor_size:
            return True
        
        # Preserve integer tensors (likely already quantized)
        if tensor.dtype in [torch.int8, torch.int16, torch.int32, torch.int64, torch.uint8]:
            return True
        
        # Preserve attention layers if configured
        if self.pruning_config.preserve_attention:
            if any(attn_key in key.lower() for attn_key in ['attention', 'attn', 'qkv', 'proj']):
                return True
        
        # Preserve embedding layers if configured
        if self.pruning_config.preserve_embeddings:
            if any(emb_key in key.lower() for emb_key in ['embed', 'token', 'position']):
                return True
        
        # Preserve bias terms
        if key.endswith('.bias'):
            return True
        
        # Preserve layer normalization parameters
        if any(ln_key in key.lower() for ln_key in ['norm', 'ln', 'layer_norm']):
            return True
        
        return False
    
    def _get_component_sparsity(self, component_type: str) -> float:
        """Get sparsity for a specific SDXL component."""
        # Component-specific sparsity settings
        component_sparsities = {
            'conditioner': 0.15,      # 15% sparsity for text encoder
            'diffusion_model': 0.20,  # 20% sparsity for diffusion model
            'vae': 0.10               # 10% sparsity for VAE
        }
        
        return component_sparsities.get(component_type, self.pruning_config.sparsity)
    
    def get_pruning_stats(self) -> Dict[str, Any]:
        """Get pruning-specific statistics."""
        return {
            'total_parameters_pruned': self._total_parameters_pruned,
            'total_tensors_processed': self._total_tensors_processed,
            'total_memory_saved_mb': self._total_memory_saved,
            'avg_sparsity_achieved': (
                self._total_parameters_pruned / max(self._total_tensors_processed, 1)
            ),
            'pruning_config': {
                'sparsity': self.pruning_config.sparsity,
                'method': self.pruning_config.method,
                'preserve_attention': self.pruning_config.preserve_attention,
                'preserve_embeddings': self.pruning_config.preserve_embeddings
            }
        }
    
    def clear_cache(self):
        """Clear internal caches to free memory."""
        if self._threshold_cache is not None:
            self._threshold_cache.clear()
        self._tensor_stats_cache.clear()
        logger.debug(f"Cleared caches for worker {self.worker_id}")
    
    async def cleanup_memory(self):
        """Clean up memory after pruning operations."""
        # Clear caches
        self.clear_cache()
        
        # Force garbage collection
        gc.collect()
        
        # Clear CUDA cache if available
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        # Update available memory estimate
        self._available_memory = self._get_available_memory()


# Example usage
async def example_usage():
    """Example of how to use the AsyncPruningWorker."""
    
    # Create worker config
    config = WorkerConfig(
        worker_type=WorkerType.PRUNING,
        max_concurrent_tasks=2,
        timeout_seconds=300.0
    )
    
    # Create pruning worker
    worker = AsyncPruningWorker("pruning_worker_1", config)
    
    # Set pruning configuration
    pruning_config = PruningConfig(
        sparsity=0.15,
        method="magnitude",
        preserve_attention=True,
        preserve_embeddings=True
    )
    worker.set_pruning_config(pruning_config)
    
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
            task_id="prune_example",
            worker_type=WorkerType.PRUNING,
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
        stats = worker.get_pruning_stats()
        print(f"Pruning stats: {stats}")
        
    finally:
        # Clean shutdown
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(example_usage())
