#!/usr/bin/env python3
"""
Optimized Pruning Configuration for High-Performance Scaling
===========================================================

This module provides optimized configurations for horizontal scaling
of the async pruning workers with maximum performance.
"""

from async_pruning_worker import PruningConfig
from async_worker_coordinator import WorkerConfig, WorkerType
import os
import psutil

def get_optimized_pruning_config() -> PruningConfig:
    """Get optimized pruning configuration based on system resources."""
    
    # Get system information
    cpu_count = os.cpu_count()
    memory_gb = psutil.virtual_memory().total / (1024**3)
    
    # Adaptive configuration based on system resources
    if memory_gb >= 32:
        # High-memory system
        config = PruningConfig(
            sparsity=0.15,
            method="magnitude",
            preserve_attention=False,  # Allow pruning attention layers
            preserve_embeddings=False,  # Allow pruning embedding layers
            min_tensor_size=1000,  # Only preserve very small tensors
            batch_size=100,  # Larger batch size for high-memory systems
            large_tensor_threshold=2_000_000,  # Higher threshold
            very_large_tensor_threshold=200_000_000,  # Higher threshold
            sampling_ratio=0.15,  # More sampling for accuracy
            chunk_size=2_000_000,  # Larger chunks
            enable_parallel_processing=True,
            max_parallel_tensors=min(8, cpu_count),  # Scale with CPU cores
            use_memory_mapping=False,
            cache_thresholds=True,
            adaptive_chunk_size=True
        )
    elif memory_gb >= 16:
        # Medium-memory system
        config = PruningConfig(
            sparsity=0.15,
            method="magnitude",
            preserve_attention=False,  # Allow pruning attention layers
            preserve_embeddings=False,  # Allow pruning embedding layers
            min_tensor_size=1000,  # Only preserve very small tensors
            batch_size=75,
            large_tensor_threshold=1_500_000,
            very_large_tensor_threshold=150_000_000,
            sampling_ratio=0.12,
            chunk_size=1_500_000,
            enable_parallel_processing=True,
            max_parallel_tensors=min(6, cpu_count),
            use_memory_mapping=False,
            cache_thresholds=True,
            adaptive_chunk_size=True
        )
    else:
        # Low-memory system
        config = PruningConfig(
            sparsity=0.15,
            method="magnitude",
            preserve_attention=False,  # Allow pruning attention layers
            preserve_embeddings=False,  # Allow pruning embedding layers
            min_tensor_size=1000,  # Only preserve very small tensors
            batch_size=50,
            large_tensor_threshold=1_000_000,
            very_large_tensor_threshold=100_000_000,
            sampling_ratio=0.10,
            chunk_size=1_000_000,
            enable_parallel_processing=True,
            max_parallel_tensors=min(4, cpu_count),
            use_memory_mapping=False,
            cache_thresholds=True,
            adaptive_chunk_size=True
        )
    
    return config

def get_scaled_worker_configs() -> dict:
    """Get optimized worker configurations for horizontal scaling."""
    
    cpu_count = os.cpu_count()
    memory_gb = psutil.virtual_memory().total / (1024**3)
    
    # Calculate optimal number of workers based on system resources
    if memory_gb >= 32:
        # High-memory system - can handle more workers
        pruning_workers = min(8, cpu_count)
        quantization_workers = min(4, cpu_count // 2)
        validation_workers = min(2, cpu_count // 4)
        saving_workers = min(2, cpu_count // 4)
    elif memory_gb >= 16:
        # Medium-memory system
        pruning_workers = min(6, cpu_count)
        quantization_workers = min(3, cpu_count // 2)
        validation_workers = min(2, cpu_count // 4)
        saving_workers = min(2, cpu_count // 4)
    else:
        # Low-memory system
        pruning_workers = min(4, cpu_count)
        quantization_workers = min(2, cpu_count // 2)
        validation_workers = 1
        saving_workers = 1
    
    configs = {
        WorkerType.PRUNING: WorkerConfig(
            worker_type=WorkerType.PRUNING,
            max_concurrent_tasks=pruning_workers,
            timeout_seconds=600.0,  # Longer timeout for large tensors
            retry_attempts=3,
            priority=0,  # Highest priority
            enabled=True
        ),
        WorkerType.QUANTIZATION: WorkerConfig(
            worker_type=WorkerType.QUANTIZATION,
            max_concurrent_tasks=quantization_workers,
            timeout_seconds=300.0,
            retry_attempts=3,
            priority=1,
            enabled=True
        ),
        WorkerType.VALIDATION: WorkerConfig(
            worker_type=WorkerType.VALIDATION,
            max_concurrent_tasks=validation_workers,
            timeout_seconds=180.0,
            retry_attempts=2,
            priority=2,
            enabled=True
        ),
        WorkerType.SAVING: WorkerConfig(
            worker_type=WorkerType.SAVING,
            max_concurrent_tasks=saving_workers,
            timeout_seconds=120.0,
            retry_attempts=2,
            priority=3,
            enabled=True
        )
    }
    
    return configs

def get_performance_tuning_config() -> dict:
    """Get performance tuning configuration for maximum throughput."""
    
    return {
        # Memory optimization
        'enable_memory_pooling': True,
        'memory_pool_size_mb': 1024,
        'enable_tensor_reuse': True,
        
        # Processing optimization
        'enable_batch_processing': True,
        'batch_size_multiplier': 2.0,
        'enable_prefetching': True,
        'prefetch_buffer_size': 4,
        
        # I/O optimization
        'enable_async_io': True,
        'io_buffer_size_mb': 64,
        'enable_compression': True,
        'compression_level': 6,
        
        # Monitoring
        'enable_performance_monitoring': True,
        'monitoring_interval_seconds': 30,
        'enable_detailed_logging': False,  # Reduce logging overhead
        
        # Scaling
        'auto_scale_workers': True,
        'scale_threshold_cpu': 0.8,
        'scale_threshold_memory': 0.85,
        'max_workers_per_type': 16
    }

if __name__ == "__main__":
    # Example usage
    pruning_config = get_optimized_pruning_config()
    worker_configs = get_scaled_worker_configs()
    performance_config = get_performance_tuning_config()
    
    print("Optimized Pruning Configuration:")
    print(f"Sparsity: {pruning_config.sparsity:.1%}")
    print(f"Parallel tensors: {pruning_config.max_parallel_tensors}")
    print(f"Chunk size: {pruning_config.chunk_size:,}")
    print(f"Large tensor threshold: {pruning_config.large_tensor_threshold:,}")
    
    print("\nWorker Configurations:")
    for worker_type, config in worker_configs.items():
        print(f"{worker_type.value}: {config.max_concurrent_tasks} workers, "
              f"max {config.max_concurrent_tasks} concurrent tasks")
    
    print("\nPerformance Tuning:")
    for key, value in performance_config.items():
        print(f"{key}: {value}")
