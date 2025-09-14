#!/usr/bin/env python3
"""
Async Validation Worker for SDXL Models
=======================================

This module provides an async worker for validating processed SDXL model chunks
to ensure quality and correctness after pruning and quantization operations.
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
class ValidationConfig:
    """Configuration for validation operations."""
    check_nan_inf: bool = True  # Check for NaN and Inf values
    check_value_ranges: bool = True  # Check value ranges
    check_tensor_shapes: bool = True  # Check tensor shapes
    check_memory_usage: bool = True  # Check memory usage
    tolerance: float = 1e-6  # Tolerance for numerical comparisons
    max_memory_mb: float = 1000.0  # Maximum memory per tensor
    enable_quality_metrics: bool = True  # Enable quality metrics calculation


@dataclass
class ValidationResult:
    """Result of a validation operation."""
    chunk_id: int
    validation_passed: bool
    tensors_validated: int
    issues_found: List[str]
    quality_score: float
    processing_time: float
    memory_usage_mb: float


class AsyncValidationWorker(AsyncWorker):
    """Async worker for validating SDXL model chunks."""
    
    def __init__(self, worker_id: str, config: WorkerConfig):
        super().__init__(worker_id, config)
        self.validation_config = ValidationConfig()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Validation statistics
        self._total_tensors_validated = 0
        self._total_issues_found = 0
        self._total_validation_time = 0.0
        
        logger.info(f"AsyncValidationWorker {worker_id} initialized on device: {self.device}")
    
    def set_validation_config(self, config: ValidationConfig):
        """Set the validation configuration."""
        self.validation_config = config
        logger.info(f"Updated validation config: tolerance={config.tolerance}, "
                   f"max_memory={config.max_memory_mb}MB")
    
    async def _execute_task(self, task: Task) -> TaskResult:
        """Execute a validation task."""
        start_time = time.time()
        
        try:
            # Extract task data
            chunk_data = task.data
            chunk_id = chunk_data.get('chunk_id', 0)
            tensors = chunk_data.get('tensors', {})
            
            if not tensors:
                raise ValueError("No tensors provided for validation")
            
            logger.debug(f"Validating chunk {chunk_id} with {len(tensors)} tensors")
            
            # Validate tensors
            result = await self._validate_tensors(tensors, chunk_id)
            
            # Update global statistics
            self._total_tensors_validated += result.tensors_validated
            self._total_issues_found += len(result.issues_found)
            self._total_validation_time += result.processing_time
            
            processing_time = time.time() - start_time
            
            if result.validation_passed:
                logger.debug(f"Chunk {chunk_id} validation passed: {result.tensors_validated} tensors, "
                           f"quality score: {result.quality_score:.3f}")
            else:
                logger.warning(f"Chunk {chunk_id} validation failed: {len(result.issues_found)} issues found")
            
            return TaskResult(
                task_id=task.task_id,
                success=result.validation_passed,
                result=result,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Validation task {task.task_id} failed: {e}")
            
            return TaskResult(
                task_id=task.task_id,
                success=False,
                error=e,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
    
    async def _validate_tensors(self, tensors: Dict[str, torch.Tensor], chunk_id: int) -> ValidationResult:
        """Validate a set of tensors."""
        issues_found = []
        tensors_validated = 0
        quality_scores = []
        total_memory_usage = 0.0
        
        for key, tensor in tensors.items():
            if not isinstance(tensor, torch.Tensor):
                issues_found.append(f"Non-tensor object found: {key}")
                continue
            
            # Validate individual tensor
            tensor_issues, quality_score, memory_usage = await self._validate_single_tensor(tensor, key)
            
            issues_found.extend(tensor_issues)
            quality_scores.append(quality_score)
            total_memory_usage += memory_usage
            tensors_validated += 1
        
        # Calculate overall quality score
        overall_quality_score = np.mean(quality_scores) if quality_scores else 0.0
        
        # Determine if validation passed
        validation_passed = len(issues_found) == 0
        
        return ValidationResult(
            chunk_id=chunk_id,
            validation_passed=validation_passed,
            tensors_validated=tensors_validated,
            issues_found=issues_found,
            quality_score=overall_quality_score,
            processing_time=0.0,  # Will be set by caller
            memory_usage_mb=total_memory_usage
        )
    
    async def _validate_single_tensor(self, tensor: torch.Tensor, key: str) -> Tuple[List[str], float, float]:
        """Validate a single tensor."""
        issues = []
        quality_score = 1.0
        memory_usage = tensor.numel() * tensor.element_size() / (1024 * 1024)
        
        # Run validation in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            self._validate_tensor_sync, 
            tensor, 
            key, 
            memory_usage
        )
    
    def _validate_tensor_sync(self, tensor: torch.Tensor, key: str, memory_usage: float) -> Tuple[List[str], float, float]:
        """Synchronous tensor validation."""
        issues = []
        quality_score = 1.0
        
        try:
            # Check for NaN and Inf values
            if self.validation_config.check_nan_inf:
                if torch.isnan(tensor).any():
                    issues.append(f"NaN values found in {key}")
                    quality_score *= 0.5
                
                if torch.isinf(tensor).any():
                    issues.append(f"Inf values found in {key}")
                    quality_score *= 0.5
            
            # Check value ranges
            if self.validation_config.check_value_ranges:
                if tensor.numel() > 0:
                    min_val = tensor.min().item()
                    max_val = tensor.max().item()
                    
                    # Check for extreme values
                    if abs(min_val) > 1e6 or abs(max_val) > 1e6:
                        issues.append(f"Extreme values in {key}: min={min_val:.2e}, max={max_val:.2e}")
                        quality_score *= 0.8
                    
                    # Check for zero tensor
                    if min_val == max_val == 0:
                        issues.append(f"Zero tensor detected: {key}")
                        quality_score *= 0.3
            
            # Check tensor shapes
            if self.validation_config.check_tensor_shapes:
                if len(tensor.shape) == 0:
                    issues.append(f"Scalar tensor: {key}")
                    quality_score *= 0.9
                
                if any(dim == 0 for dim in tensor.shape):
                    issues.append(f"Empty dimension in {key}: {tensor.shape}")
                    quality_score *= 0.1
            
            # Check memory usage
            if self.validation_config.check_memory_usage:
                if memory_usage > self.validation_config.max_memory_mb:
                    issues.append(f"Excessive memory usage in {key}: {memory_usage:.2f}MB")
                    quality_score *= 0.7
            
            # Calculate additional quality metrics
            if self.validation_config.enable_quality_metrics:
                quality_score *= self._calculate_quality_metrics(tensor, key)
            
        except Exception as e:
            issues.append(f"Validation error for {key}: {e}")
            quality_score = 0.0
        
        return issues, quality_score, memory_usage
    
    def _calculate_quality_metrics(self, tensor: torch.Tensor, key: str) -> float:
        """Calculate additional quality metrics for a tensor."""
        try:
            if tensor.numel() == 0:
                return 0.0
            
            # Calculate sparsity (ratio of zero values)
            sparsity = (tensor == 0).float().mean().item()
            
            # Calculate variance (measure of value distribution)
            variance = tensor.var().item()
            
            # Calculate condition number (for square matrices)
            condition_score = 1.0
            if len(tensor.shape) == 2 and tensor.shape[0] == tensor.shape[1]:
                try:
                    # Use SVD to estimate condition number
                    U, S, V = torch.svd(tensor)
                    if S.min() > 0:
                        condition_number = S.max() / S.min()
                        # Normalize condition number (lower is better)
                        condition_score = 1.0 / (1.0 + np.log10(condition_number))
                except:
                    pass
            
            # Combine metrics
            quality_score = (
                0.4 * (1.0 - sparsity) +  # Prefer non-sparse tensors
                0.3 * min(variance / 1e6, 1.0) +  # Prefer reasonable variance
                0.3 * condition_score  # Prefer well-conditioned matrices
            )
            
            return max(0.0, min(1.0, quality_score))
            
        except Exception as e:
            logger.debug(f"Quality metrics calculation failed for {key}: {e}")
            return 0.5  # Default score
    
    def get_validation_stats(self) -> Dict[str, Any]:
        """Get validation-specific statistics."""
        return {
            'total_tensors_validated': self._total_tensors_validated,
            'total_issues_found': self._total_issues_found,
            'total_validation_time': self._total_validation_time,
            'avg_validation_time': self._total_validation_time / max(self._total_tensors_validated, 1),
            'validation_config': {
                'check_nan_inf': self.validation_config.check_nan_inf,
                'check_value_ranges': self.validation_config.check_value_ranges,
                'check_tensor_shapes': self.validation_config.check_tensor_shapes,
                'check_memory_usage': self.validation_config.check_memory_usage,
                'tolerance': self.validation_config.tolerance,
                'max_memory_mb': self.validation_config.max_memory_mb
            }
        }
    
    async def cleanup_memory(self):
        """Clean up memory after validation operations."""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.debug(f"Memory cleanup completed for worker {self.worker_id}")


# Example usage
async def example_usage():
    """Example of how to use the AsyncValidationWorker."""
    
    # Create worker config
    config = WorkerConfig(
        worker_type=WorkerType.VALIDATION,
        max_concurrent_tasks=2,
        timeout_seconds=180.0
    )
    
    # Create validation worker
    worker = AsyncValidationWorker("validation_worker_1", config)
    
    # Set validation configuration
    validation_config = ValidationConfig(
        check_nan_inf=True,
        check_value_ranges=True,
        check_tensor_shapes=True,
        check_memory_usage=True,
        tolerance=1e-6,
        max_memory_mb=1000.0
    )
    worker.set_validation_config(validation_config)
    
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
            task_id="validate_example",
            worker_type=WorkerType.VALIDATION,
            data={
                'chunk_id': 0,
                'tensors': example_tensors
            }
        )
        
        # Submit task
        await worker.submit_task(task)
        
        # Wait a bit for processing
        await asyncio.sleep(2)
        
        # Get stats
        stats = worker.get_validation_stats()
        print(f"Validation stats: {stats}")
        
    finally:
        # Clean shutdown
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(example_usage())
