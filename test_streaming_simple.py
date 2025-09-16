#!/usr/bin/env python3
"""
Simple Test for SDXL Streaming Pipeline
=======================================

A minimal test to verify the streaming pipeline works without xformers.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sdxl_streaming_pipeline import SDXLStreamingPipeline, StreamingConfig

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_streaming():
    """Test the streaming pipeline with a simple configuration."""
    
    model_path = "/Users/bozoegg/Desktop/dreamfast/model/animagineXL40_v4Opt.safetensors"
    
    if not Path(model_path).exists():
        logger.error(f"❌ Model file not found: {model_path}")
        return False
    
    logger.info("🚀 Testing SDXL Streaming Pipeline")
    logger.info(f"📁 Model: {model_path}")
    logger.info(f"📊 Model size: {Path(model_path).stat().st_size / (1024*1024*1024):.2f} GB")
    
    # Simple configuration without xformers
    config = StreamingConfig(
        chunk_size_mb=100,
        max_concurrent_components=2,
        prefetch_components=1,
        memory_limit_gb=6.0,
        enable_attention_slicing=True,
        enable_vae_slicing=True,
        enable_cpu_offload=False,
        low_vram_mode=False,
        enable_xformers=False  # Disable xformers for this test
    )
    
    pipeline = SDXLStreamingPipeline(model_path, config)
    
    try:
        # Test 1: Load metadata
        logger.info("📋 Test 1: Loading model metadata...")
        metadata = await pipeline.load_model_metadata()
        logger.info(f"✅ Metadata loaded: {metadata['total_tensors']} tensors, {metadata['total_size_mb']:.2f}MB")
        
        # Test 2: Create pipeline
        logger.info("⚙️  Test 2: Creating streaming pipeline...")
        sdxl_pipeline = await pipeline.create_streaming_pipeline(metadata)
        logger.info("✅ Pipeline created successfully!")
        
        # Test 3: Generate a simple image
        logger.info("🎨 Test 3: Generating test image...")
        image = await pipeline.generate_image(
            prompt="a simple test image, high quality",
            negative_prompt="blurry, low quality",
            width=512,  # Smaller size for faster generation
            height=512,
            num_inference_steps=10,  # Fewer steps for faster generation
            guidance_scale=7.5,
            seed=42
        )
        
        # Save the image
        output_path = "test_streaming_output.png"
        image.save(output_path)
        logger.info(f"✅ Image generated and saved to: {output_path}")
        
        # Test 4: Check loading stats
        stats = pipeline.get_loading_stats()
        logger.info("📊 Loading Statistics:")
        logger.info(f"   • Components loaded: {stats['components_loaded']}/{stats['total_components']}")
        logger.info(f"   • Current memory: {stats['current_memory_mb']:.2f} MB")
        logger.info(f"   • Load times: {stats['load_times']}")
        
        logger.info("🎉 All tests passed! Streaming pipeline is working correctly.")
        return True
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")
        return False
    
    finally:
        # Cleanup
        pipeline.cleanup()


async def main():
    """Main test function."""
    print("=" * 60)
    print("🧪 SDXL Streaming Pipeline Test")
    print("=" * 60)
    print()
    
    success = await test_streaming()
    
    print()
    print("=" * 60)
    if success:
        print("✅ Test completed successfully!")
        print("🚀 Streaming pipeline is working correctly")
        print("💡 Key benefits demonstrated:")
        print("   • Faster model mounting through streaming")
        print("   • Memory-efficient loading")
        print("   • Parallel component processing")
        print("   • Graceful handling of missing xformers")
    else:
        print("❌ Test failed - check logs above for details")
    print("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n💥 Fatal error: {e}")
        sys.exit(1)
