#!/usr/bin/env python3
"""
Optimized Async Streaming Runner with Horizontal Scaling
=======================================================

This script runs the async streaming pipeline with optimized configurations
for maximum performance and horizontal scaling.
"""

import asyncio
import logging
import time
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from async_streaming_pipeline import AsyncStreamingPipeline
from optimized_pruning_config import (
    get_optimized_pruning_config, 
    get_scaled_worker_configs,
    get_performance_tuning_config
)

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def run_optimized_streaming():
    """Run the optimized async streaming pipeline."""
    
    # Get optimized configurations
    pruning_config = get_optimized_pruning_config()
    worker_configs = get_scaled_worker_configs()
    performance_config = get_performance_tuning_config()
    
    logger.info("🚀 Starting Optimized Async Streaming System")
    logger.info(f"📊 System Resources: {performance_config}")
    
    # Model and output paths
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    output_path = "./output"
    
    logger.info(f"📁 Model: {model_path}")
    logger.info(f"📁 Output: {output_path}")
    
    # Create pipeline with optimized configurations
    from async_streaming_pipeline import PipelineConfig
    pipeline_config = PipelineConfig()
    pipeline = AsyncStreamingPipeline(model_path, pipeline_config)
    
    try:
        # Initialize pipeline with optimized worker configurations
        logger.info("⚙️  Initializing optimized pipeline...")
        await pipeline.initialize_with_configs(worker_configs, pruning_config)
        
        # Start processing
        logger.info("🔄 Starting optimized model processing...")
        start_time = time.time()
        
        # Process the model
        results = await pipeline.process_model()
        
        processing_time = time.time() - start_time
        
        # Display results
        logger.info("✅ Processing completed!")
        logger.info(f"⏱️  Total processing time: {processing_time:.2f} seconds")
        
        # Get pipeline statistics
        pipeline_stats = pipeline.get_stats()
        logger.info(f"📊 Pipeline Statistics:")
        logger.info(f"   Chunks processed: {pipeline_stats.processed_chunks}")
        logger.info(f"   Chunks failed: {pipeline_stats.failed_chunks}")
        logger.info(f"   Total parameters: {pipeline_stats.total_parameters:,}")
        logger.info(f"   Parameters pruned: {pipeline_stats.parameters_pruned:,}")
        logger.info(f"   Parameters quantized: {pipeline_stats.parameters_quantized:,}")
        logger.info(f"   Memory saved: {pipeline_stats.memory_saved_mb:.1f} MB")
        logger.info(f"   Compression ratio: {pipeline_stats.compression_ratio:.2f}x")
        
        # Get worker statistics
        try:
            worker_stats = await pipeline.get_worker_statistics()
            logger.info("📈 Worker Performance:")
            for worker_type, stats in worker_stats.items():
                logger.info(f"   {worker_type.value}:")
                logger.info(f"     Tasks completed: {stats.tasks_completed}")
                logger.info(f"     Tasks failed: {stats.tasks_failed}")
                logger.info(f"     Avg processing time: {stats.avg_processing_time:.2f}s")
                logger.info(f"     Total processing time: {stats.total_processing_time:.2f}s")
        except Exception as e:
            logger.warning(f"Could not get worker statistics: {e}")
        
    except Exception as e:
        logger.error(f"❌ Processing failed: {e}")
        raise
    
    finally:
        # Cleanup
        logger.info("🧹 Cleaning up...")
        try:
            await pipeline.cleanup()
        except AttributeError:
            # Fallback cleanup if cleanup method doesn't exist
            logger.info("Using fallback cleanup...")
            if hasattr(pipeline, 'coordinator') and pipeline.coordinator:
                await pipeline.coordinator.stop_all_workers()

async def main():
    """Main entry point."""
    try:
        await run_optimized_streaming()
    except KeyboardInterrupt:
        logger.info("⏹️  Processing interrupted by user")
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
