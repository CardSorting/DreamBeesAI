#!/usr/bin/env python3
"""
Main Async Streaming Example for SDXL Model Processing
=====================================================

This script demonstrates the complete async streaming system for processing
SDXL models with multiple workers for pruning and quantization operations.

Usage:
    python main_async_streaming_example.py --model_path /path/to/model.safetensors
"""

import asyncio
import argparse
import logging
import time
from pathlib import Path
from typing import Optional

from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig
from async_model_streamer import AsyncModelStreamer, StreamConfig
from async_worker_coordinator import AsyncWorkerCoordinator, WorkerConfig, WorkerType
from async_pruning_worker import AsyncPruningWorker, PruningConfig
from async_quantization_worker import AsyncQuantizationWorker, QuantizationConfig
from async_validation_worker import AsyncValidationWorker, ValidationConfig
from async_saving_worker import AsyncSavingWorker, SavingConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def demonstrate_individual_components():
    """Demonstrate individual components of the async streaming system."""
    logger.info("=== Demonstrating Individual Components ===")
    
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    
    # 1. Model Streamer Demo
    logger.info("1. Testing Model Streamer...")
    stream_config = StreamConfig(
        chunk_size_mb=50,
        max_concurrent_chunks=2,
        prefetch_chunks=1,
        memory_limit_gb=4.0
    )
    
    streamer = AsyncModelStreamer(model_path, stream_config)
    
    try:
        # Load metadata
        metadata = await streamer.load_model_metadata()
        logger.info(f"Model metadata loaded: {metadata['total_tensors']} tensors, "
                   f"{metadata['total_size_mb']:.2f}MB")
        
        # Create chunks
        chunks = await streamer.create_chunks(metadata)
        logger.info(f"Created {len(chunks)} chunks")
        
        # Stream first few chunks
        for i, chunk in enumerate(chunks[:3]):  # Process first 3 chunks
            streamed_chunk = await streamer.stream_chunk(chunk)
            logger.info(f"Streamed chunk {i}: {len(streamed_chunk.tensors)} tensors, "
                       f"{streamed_chunk.size_mb:.2f}MB")
            
            # Clean up
            streamed_chunk.tensors.clear()
    
    except Exception as e:
        logger.error(f"Model streamer demo failed: {e}")
    
    # 2. Worker Coordinator Demo
    logger.info("2. Testing Worker Coordinator...")
    
    coordinator = AsyncWorkerCoordinator()
    
    # Register worker configs
    coordinator.register_worker_config(WorkerConfig(
        worker_type=WorkerType.PRUNING,
        max_concurrent_tasks=2,
        priority=1
    ))
    
    coordinator.register_worker_config(WorkerConfig(
        worker_type=WorkerType.QUANTIZATION,
        max_concurrent_tasks=1,
        priority=2
    ))
    
    try:
        # Create workers
        pruning_worker_id = await coordinator.create_worker(WorkerType.PRUNING)
        quant_worker_id = await coordinator.create_worker(WorkerType.QUANTIZATION)
        
        # Configure workers
        pruning_worker = coordinator.workers[pruning_worker_id]
        if isinstance(pruning_worker, AsyncPruningWorker):
            pruning_config = PruningConfig(
                sparsity=0.15,
                method="magnitude",
                preserve_attention=True
            )
            pruning_worker.set_pruning_config(pruning_config)
        
        quant_worker = coordinator.workers[quant_worker_id]
        if isinstance(quant_worker, AsyncQuantizationWorker):
            quant_config = QuantizationConfig(
                method="int8",
                per_channel=True,
                symmetric=True
            )
            quant_worker.set_quantization_config(quant_config)
        
        # Start workers
        await coordinator.start_all_workers()
        
        # Get system stats
        stats = coordinator.get_system_stats()
        logger.info(f"Worker system stats: {stats}")
        
        # Stop workers
        await coordinator.stop_all_workers()
    
    except Exception as e:
        logger.error(f"Worker coordinator demo failed: {e}")


async def demonstrate_full_pipeline(model_path: str, output_dir: str):
    """Demonstrate the full async streaming pipeline."""
    logger.info("=== Demonstrating Full Async Streaming Pipeline ===")
    
    # Create pipeline configuration
    config = PipelineConfig(
        # Model streaming
        chunk_size_mb=100,
        max_concurrent_chunks=3,
        prefetch_chunks=2,
        memory_limit_gb=8.0,
        
        # Worker configuration
        num_pruning_workers=2,
        num_quantization_workers=1,
        num_validation_workers=1,
        num_saving_workers=1,
        
        # Processing configuration
        enable_pruning=True,
        enable_quantization=True,
        enable_validation=True,
        enable_saving=True,
        
        # Pruning configuration
        pruning_sparsity=0.15,
        pruning_method="magnitude",
        preserve_attention=True,
        preserve_embeddings=True,
        
        # Quantization configuration
        quantization_method="int8",
        per_channel_quantization=True,
        symmetric_quantization=True,
        
        # Output configuration
        output_dir=output_dir,
        save_intermediate=True,
        save_final_model=True,
        
        # Performance configuration
        max_processing_time=3600.0,  # 1 hour
        progress_report_interval=30.0  # 30 seconds
    )
    
    # Create and run pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        logger.info(f"Starting full pipeline processing for {model_path}")
        start_time = time.time()
        
        # Process the model
        stats = await pipeline.process_model()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Print results
        logger.info("=== Processing Results ===")
        logger.info(f"Total processing time: {total_time:.2f} seconds")
        logger.info(f"Chunks processed: {stats.processed_chunks}/{stats.total_chunks}")
        logger.info(f"Success rate: {stats.processed_chunks/max(stats.total_chunks, 1)*100:.1f}%")
        logger.info(f"Parameters pruned: {stats.parameters_pruned:,}")
        logger.info(f"Parameters quantized: {stats.parameters_quantized:,}")
        logger.info(f"Memory saved: {stats.memory_saved_mb:.2f}MB")
        logger.info(f"Compression ratio: {stats.compression_ratio:.2f}x")
        
        # Print output files
        output_path = Path(output_dir)
        if output_path.exists():
            files = list(output_path.glob("*"))
            logger.info(f"Output files created: {len(files)}")
            for file in files:
                logger.info(f"  - {file.name} ({file.stat().st_size / (1024*1024):.2f}MB)")
    
    except Exception as e:
        logger.error(f"Full pipeline processing failed: {e}")
        raise


async def demonstrate_parallel_processing():
    """Demonstrate parallel processing capabilities."""
    logger.info("=== Demonstrating Parallel Processing ===")
    
    # Create multiple workers of the same type
    coordinator = AsyncWorkerCoordinator()
    
    # Register config for multiple pruning workers
    coordinator.register_worker_config(WorkerConfig(
        worker_type=WorkerType.PRUNING,
        max_concurrent_tasks=1,
        priority=1
    ))
    
    try:
        # Create multiple pruning workers
        worker_ids = []
        for i in range(3):
            worker_id = await coordinator.create_worker(WorkerType.PRUNING)
            worker_ids.append(worker_id)
            
            # Configure each worker
            worker = coordinator.workers[worker_id]
            if isinstance(worker, AsyncPruningWorker):
                pruning_config = PruningConfig(
                    sparsity=0.1 + i * 0.05,  # Different sparsity for each worker
                    method="magnitude"
                )
                worker.set_pruning_config(pruning_config)
        
        # Start all workers
        await coordinator.start_all_workers()
        
        # Create test tasks
        test_tensors = {
            f'layer{i}.weight': torch.randn(100, 100)
            for i in range(5)
        }
        
        # Submit tasks to different workers
        tasks = []
        for i in range(5):
            task = Task(
                task_id=f"parallel_task_{i}",
                worker_type=WorkerType.PRUNING,
                data={
                    'chunk_id': i,
                    'tensors': test_tensors,
                    'component_type': 'diffusion_model'
                }
            )
            task_id = await coordinator.submit_task(task)
            tasks.append(task_id)
        
        logger.info(f"Submitted {len(tasks)} parallel tasks")
        
        # Wait a bit for processing
        await asyncio.sleep(3)
        
        # Get stats
        stats = coordinator.get_system_stats()
        logger.info(f"Parallel processing stats: {stats}")
        
        # Stop workers
        await coordinator.stop_all_workers()
    
    except Exception as e:
        logger.error(f"Parallel processing demo failed: {e}")


async def main():
    """Main function to run the async streaming examples."""
    parser = argparse.ArgumentParser(description="Async Streaming System for SDXL Models")
    parser.add_argument("--model_path", 
                       default="/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors",
                       help="Path to the SDXL model file")
    parser.add_argument("--output_dir", 
                       default="./output",
                       help="Output directory for processed models")
    parser.add_argument("--demo", 
                       choices=["individual", "pipeline", "parallel", "all"],
                       default="all",
                       help="Which demo to run")
    parser.add_argument("--verbose", "-v", 
                       action="store_true",
                       help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Check if model file exists
    model_path = Path(args.model_path)
    if not model_path.exists():
        logger.error(f"Model file not found: {model_path}")
        return 1
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        if args.demo in ["individual", "all"]:
            await demonstrate_individual_components()
        
        if args.demo in ["pipeline", "all"]:
            await demonstrate_full_pipeline(str(model_path), str(output_dir))
        
        if args.demo in ["parallel", "all"]:
            await demonstrate_parallel_processing()
        
        logger.info("=== All demonstrations completed successfully! ===")
        return 0
    
    except KeyboardInterrupt:
        logger.info("Demo interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Demo failed: {e}")
        return 1


if __name__ == "__main__":
    import sys
    import torch
    
    # Check if PyTorch is available
    if not torch.cuda.is_available():
        logger.warning("CUDA not available, using CPU for processing")
    
    # Run the main function
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
