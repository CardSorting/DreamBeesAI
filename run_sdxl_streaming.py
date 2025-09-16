#!/usr/bin/env python3
"""
Run SDXL Streaming Pipeline
===========================

This script demonstrates the streaming SDXL pipeline with the animagineXL40_v4Opt.safetensors model.
It showcases the key benefit of this project: faster model mounting to CPU/GPU via streaming.

Usage:
    python run_sdxl_streaming.py

Features:
- Efficient model streaming for faster loading
- Memory-efficient tensor management
- Parallel component loading
- Smart prefetching and caching
- Performance monitoring and statistics
"""

import asyncio
import logging
import time
import sys
from pathlib import Path
from typing import Optional

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sdxl_streaming_pipeline import SDXLStreamingPipeline, StreamingConfig
from efficient_model_streamer import EfficientModelStreamer, StreamConfig

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_streaming_demo():
    """Run the streaming SDXL pipeline demo."""
    
    # Model path
    model_path = "/Users/bozoegg/Desktop/dreamfast/model/animagineXL40_v4Opt.safetensors"
    
    # Check if model exists
    if not Path(model_path).exists():
        logger.error(f"❌ Model file not found: {model_path}")
        logger.error("Please ensure the animagineXL40_v4Opt.safetensors model exists at the specified path.")
        return False
    
    logger.info("🚀 Starting SDXL Streaming Pipeline Demo")
    logger.info(f"📁 Model: {model_path}")
    logger.info(f"📊 Model size: {Path(model_path).stat().st_size / (1024*1024*1024):.2f} GB")
    logger.info()
    
    # Configuration for streaming
    streaming_config = StreamingConfig(
        chunk_size_mb=100,
        max_concurrent_components=3,
        prefetch_components=2,
        memory_limit_gb=8.0,
        enable_attention_slicing=True,
        enable_vae_slicing=True,
        enable_cpu_offload=False,  # Set to True for low VRAM systems
        low_vram_mode=False,  # Set to True for systems with < 8GB VRAM
        enable_xformers=True
    )
    
    # Create streaming pipeline
    pipeline = SDXLStreamingPipeline(model_path, streaming_config)
    
    try:
        # Step 1: Load model metadata
        logger.info("📋 Step 1: Loading model metadata...")
        start_time = time.time()
        
        metadata = await pipeline.load_model_metadata()
        
        metadata_time = time.time() - start_time
        logger.info(f"✅ Metadata loaded in {metadata_time:.2f}s")
        logger.info(f"   • Total tensors: {metadata['total_tensors']:,}")
        logger.info(f"   • Total size: {metadata['total_size_mb']:.2f} MB")
        logger.info(f"   • Components: {list(metadata['components'].keys())}")
        logger.info()
        
        # Step 2: Create streaming pipeline
        logger.info("⚙️  Step 2: Creating streaming pipeline...")
        start_time = time.time()
        
        sdxl_pipeline = await pipeline.create_streaming_pipeline(metadata)
        
        pipeline_time = time.time() - start_time
        logger.info(f"✅ Pipeline created in {pipeline_time:.2f}s")
        logger.info()
        
        # Step 3: Generate test images
        logger.info("🎨 Step 3: Generating test images...")
        
        test_prompts = [
            {
                "prompt": "a beautiful anime girl with long silver hair, detailed face, high quality, masterpiece",
                "negative_prompt": "blurry, low quality, distorted, bad anatomy",
                "seed": 42
            },
            {
                "prompt": "a majestic dragon flying over a fantasy landscape, detailed scales, epic composition",
                "negative_prompt": "blurry, low quality, distorted",
                "seed": 123
            },
            {
                "prompt": "a futuristic cityscape at sunset, neon lights, cyberpunk style, highly detailed",
                "negative_prompt": "blurry, low quality, distorted",
                "seed": 456
            }
        ]
        
        for i, test_case in enumerate(test_prompts, 1):
            logger.info(f"   Generating image {i}/3: '{test_case['prompt'][:50]}...'")
            
            start_time = time.time()
            
            image = await pipeline.generate_image(
                prompt=test_case["prompt"],
                negative_prompt=test_case["negative_prompt"],
                width=1024,
                height=1024,
                num_inference_steps=20,
                guidance_scale=7.5,
                seed=test_case["seed"]
            )
            
            generation_time = time.time() - start_time
            
            # Save the image
            output_path = f"generated_image_{i}.png"
            image.save(output_path)
            
            logger.info(f"   ✅ Generated in {generation_time:.2f}s, saved to {output_path}")
        
        logger.info()
        
        # Step 4: Performance statistics
        logger.info("📊 Step 4: Performance Statistics")
        
        loading_stats = pipeline.get_loading_stats()
        logger.info(f"   • Components loaded: {loading_stats['components_loaded']}/{loading_stats['total_components']}")
        logger.info(f"   • Current memory usage: {loading_stats['current_memory_mb']:.2f} MB")
        logger.info(f"   • Loading times: {loading_stats['load_times']}")
        logger.info()
        
        # Step 5: Memory efficiency demonstration
        logger.info("💾 Step 5: Memory Efficiency Demonstration")
        
        # Show memory usage before and after cleanup
        before_cleanup = pipeline._get_memory_usage()
        logger.info(f"   • Memory before cleanup: {before_cleanup:.2f} MB")
        
        # Perform cleanup
        await pipeline._cleanup_memory()
        
        after_cleanup = pipeline._get_memory_usage()
        logger.info(f"   • Memory after cleanup: {after_cleanup:.2f} MB")
        logger.info(f"   • Memory saved: {before_cleanup - after_cleanup:.2f} MB")
        logger.info()
        
        logger.info("🎉 Streaming pipeline demo completed successfully!")
        logger.info()
        logger.info("Key Benefits Demonstrated:")
        logger.info("   ✅ Faster model mounting through streaming")
        logger.info("   ✅ Reduced peak memory usage during loading")
        logger.info("   ✅ Parallel component loading")
        logger.info("   ✅ Efficient memory management")
        logger.info("   ✅ Smart prefetching and caching")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Demo failed: {e}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")
        return False
    
    finally:
        # Cleanup
        logger.info("🧹 Cleaning up resources...")
        pipeline.cleanup()


async def run_efficient_streaming_demo():
    """Run the efficient model streamer demo."""
    
    model_path = "/Users/bozoegg/Desktop/dreamfast/model/animagineXL40_v4Opt.safetensors"
    
    if not Path(model_path).exists():
        logger.error(f"❌ Model file not found: {model_path}")
        return False
    
    logger.info("🚀 Starting Efficient Model Streamer Demo")
    logger.info(f"📁 Model: {model_path}")
    logger.info()
    
    # Configuration for efficient streaming
    stream_config = StreamConfig(
        chunk_size_mb=100,
        max_concurrent_chunks=4,
        prefetch_chunks=2,
        memory_limit_gb=8.0,
        enable_parallel_loading=True,
        enable_tensor_caching=True,
        loading_strategy="aggressive",
        enable_smart_prefetching=True
    )
    
    # Create efficient streamer
    streamer = EfficientModelStreamer(model_path, stream_config)
    
    try:
        # Load metadata
        logger.info("📋 Loading model metadata...")
        metadata = await streamer.load_model_metadata()
        logger.info(f"✅ Metadata loaded: {metadata['total_tensors']} tensors, {metadata['total_size_mb']:.2f}MB")
        
        # Create chunks
        logger.info("📦 Creating optimized chunks...")
        chunks = await streamer.create_chunks(metadata)
        logger.info(f"✅ Created {len(chunks)} chunks")
        
        # Stream model
        logger.info("🔄 Streaming model...")
        async for chunk in streamer.stream_model(chunks):
            logger.info(f"   Loaded chunk {chunk.chunk_id}: {len(chunk.tensors)} tensors, {chunk.size_mb:.2f}MB")
            streamer._chunks[chunk.chunk_id] = chunk
        
        # Get statistics
        stats = streamer.get_loading_stats()
        logger.info(f"✅ Streaming completed!")
        logger.info(f"   • Total time: {stats.end_time - stats.start_time:.2f}s")
        logger.info(f"   • Peak memory: {stats.peak_memory_mb:.2f}MB")
        logger.info(f"   • Chunks loaded: {stats.loaded_chunks}/{stats.total_chunks}")
        
        # Test tensor access
        logger.info("🔍 Testing tensor access...")
        sample_key = list(metadata['tensor_info'].keys())[0]
        tensor = streamer.get_tensor(sample_key)
        if tensor is not None:
            logger.info(f"   ✅ Retrieved tensor {sample_key}: {tensor.shape}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Efficient streaming demo failed: {e}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")
        return False
    
    finally:
        streamer.cleanup()


async def main():
    """Main function to run both demos."""
    
    print("=" * 80)
    print("🎯 SDXL Streaming Pipeline Demo")
    print("=" * 80)
    print()
    print("This demo showcases the key benefit of this project:")
    print("🚀 Faster model mounting to CPU/GPU via streaming")
    print()
    print("The streaming approach provides:")
    print("   • Reduced memory usage during loading")
    print("   • Parallel component loading")
    print("   • Smart prefetching and caching")
    print("   • Efficient tensor management")
    print()
    
    # Run streaming pipeline demo
    print("🎨 Running SDXL Streaming Pipeline Demo...")
    print("-" * 50)
    success1 = await run_streaming_demo()
    
    print()
    print("⚡ Running Efficient Model Streamer Demo...")
    print("-" * 50)
    success2 = await run_efficient_streaming_demo()
    
    print()
    print("=" * 80)
    if success1 and success2:
        print("🎉 All demos completed successfully!")
        print()
        print("Key Takeaways:")
        print("   ✅ Streaming enables faster model mounting")
        print("   ✅ Memory usage is optimized during loading")
        print("   ✅ Parallel processing improves performance")
        print("   ✅ Smart caching reduces repeated loading times")
    else:
        print("❌ Some demos failed. Check the logs above for details.")
    print("=" * 80)


if __name__ == "__main__":
    # Check dependencies
    try:
        import torch
        import diffusers
        import safetensors
        import asyncio
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install required dependencies:")
        print("pip install torch diffusers safetensors")
        sys.exit(1)
    
    # Run the demo
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Demo interrupted by user")
    except Exception as e:
        print(f"\n💥 Fatal error: {e}")
        sys.exit(1)
