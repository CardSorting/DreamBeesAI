#!/usr/bin/env python3
"""
Example: Monitor Streaming Model Loading Progress
================================================

This example shows how to monitor the streaming model loading progress
and know exactly when it's finished.
"""

import asyncio
import time
import sys
from pathlib import Path

# Add the backend src directory to Python path
backend_src = Path(__file__).parent / "src"
sys.path.insert(0, str(backend_src))

from production_pipeline import ProductionDiffusionPipeline, StreamingConfig

async def monitor_streaming_progress():
    """Example of how to monitor streaming loading progress."""
    
    # Create streaming configuration
    config = StreamingConfig(
        chunk_size_mb=50,  # Smaller chunks for more granular progress
        max_concurrent_chunks=2,
        prefetch_chunks=1,
        enable_tensor_compression=True,
        loading_strategy="ultra_aggressive"
    )
    
    # Initialize pipeline
    pipeline = ProductionDiffusionPipeline(
        streaming_config=config
    )
    
    print("🚀 Starting streaming model load with progress monitoring...")
    start_time = time.time()
    
    try:
        # Load model with progress tracking
        result = await pipeline.load_model("GALFreak")
        
        # Check completion status
        if result["status"] == "streamed":
            print("✅ Model loading completed successfully!")
            
            # Display detailed statistics
            loading_time = result["loading_time"]
            streaming_stats = result.get("streaming_stats", {})
            
            print(f"\n📊 Loading Summary:")
            print(f"   ⏱️  Total time: {loading_time:.3f}s")
            print(f"   📦 Chunks loaded: {streaming_stats.get('chunks_loaded', 0)}/{streaming_stats.get('total_chunks', 0)}")
            print(f"   💾 Memory used: {result['memory_usage_mb']:.2f}MB")
            print(f"   🎯 Peak memory: {result['peak_memory_mb']:.2f}MB")
            
            # Show compression efficiency
            if streaming_stats.get('compression_ratios'):
                ratios = streaming_stats['compression_ratios'].values()
                avg_compression = sum(ratios) / len(ratios)
                print(f"   🗜️  Average compression: {avg_compression:.2%}")
            
            # Show bottleneck analysis
            if streaming_stats.get('bottleneck_analysis'):
                print(f"   🔍 Bottleneck Analysis:")
                for bottleneck, percentage in streaming_stats['bottleneck_analysis'].items():
                    print(f"      {bottleneck}: {percentage:.1f}%")
            
            return True
            
        elif result["status"] == "already_loaded":
            print("ℹ️  Model was already loaded")
            return True
            
        else:
            print(f"❌ Loading failed with status: {result['status']}")
            return False
            
    except Exception as e:
        print(f"❌ Error during loading: {e}")
        return False
        
    finally:
        # Always cleanup
        pipeline.cleanup()
        total_time = time.time() - start_time
        print(f"\n⏱️  Total execution time: {total_time:.3f}s")

async def monitor_with_custom_progress():
    """Example with custom progress monitoring during loading."""
    
    config = StreamingConfig(
        chunk_size_mb=25,  # Even smaller chunks for more frequent updates
        max_concurrent_chunks=1,  # Sequential for easier monitoring
    )
    
    pipeline = ProductionDiffusionPipeline(streaming_config=config)
    
    print("🔄 Starting custom progress monitoring...")
    
    # You can monitor the internal streaming stats
    def check_progress():
        stats = pipeline._streaming_stats
        if stats.total_chunks > 0:
            progress = (stats.loaded_chunks / stats.total_chunks) * 100
            print(f"📈 Progress: {progress:.1f}% ({stats.loaded_chunks}/{stats.total_chunks} chunks)")
            return progress >= 100
        return False
    
    try:
        # Start loading
        load_task = asyncio.create_task(pipeline.load_model("GALFreak"))
        
        # Monitor progress while loading
        while not load_task.done():
            check_progress()
            await asyncio.sleep(0.5)  # Check every 500ms
        
        # Get final result
        result = await load_task
        
        if result["status"] == "streamed":
            print("✅ Loading completed with custom monitoring!")
            return True
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
        
    finally:
        pipeline.cleanup()

if __name__ == "__main__":
    print("🌊 Streaming Progress Monitoring Examples")
    print("=" * 50)
    
    # Run basic monitoring
    print("\n1. Basic Progress Monitoring:")
    asyncio.run(monitor_streaming_progress())
    
    print("\n" + "=" * 50)
    
    # Run custom monitoring
    print("\n2. Custom Progress Monitoring:")
    asyncio.run(monitor_with_custom_progress())
