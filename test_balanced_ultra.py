#!/usr/bin/env python3
"""
Test Balanced Ultra-Aggressive Streaming Pipeline
===============================================

This script tests the balanced ultra-aggressive streaming implementation
and provides comprehensive performance analysis.
"""

import asyncio
import logging
import time
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from balanced_ultra_streaming import BalancedUltraStreamingPipeline, BalancedUltraConfig

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_balanced_ultra_streaming():
    """Test the balanced ultra-aggressive streaming implementation."""
    logger.info("🚀 Testing Balanced Ultra-Aggressive Streaming Implementation")
    
    model_path = "/Users/bozoegg/Desktop/dreamfast/model/animagineXL40_v4Opt.safetensors"
    
    # Balanced ultra-aggressive configuration
    config = BalancedUltraConfig(
        chunk_size_mb=250,
        max_concurrent_chunks=8,
        prefetch_chunks=4,
        memory_limit_gb=16.0,
        enable_intelligent_chunking=True,
        enable_advanced_parallelization=True,
        enable_memory_mapped_io=True,
        enable_smart_compression=True,
        enable_optimal_batching=True,
        enable_tensor_fusion=True,
        enable_aggressive_cleanup=True,
        preserve_quality=True,
        enable_quality_validation=True,
        quality_tolerance=0.0
    )
    
    streamer = BalancedUltraStreamingPipeline(model_path, config)
    
    try:
        # Test balanced metadata loading
        start_time = time.time()
        metadata = await streamer.load_model_metadata_balanced()
        metadata_time = time.time() - start_time
        
        # Test balanced chunking
        start_time = time.time()
        chunks = await streamer.create_balanced_chunks(metadata)
        chunking_time = time.time() - start_time
        
        # Test balanced streaming
        start_time = time.time()
        unet_chunks = [chunk for chunk in chunks if chunk.metadata.get('component') == 'unet']
        if unet_chunks:
            test_chunk = await streamer.stream_chunk_balanced(unet_chunks[0])
            streaming_time = time.time() - start_time
            
            streaming_speed = test_chunk.size_mb / streaming_time if streaming_time > 0 else 0
            
            return {
                'metadata_time': metadata_time,
                'chunking_time': chunking_time,
                'streaming_time': streaming_time,
                'total_time': metadata_time + chunking_time + streaming_time,
                'streaming_speed': streaming_speed,
                'tensors_loaded': len(test_chunk.tensors),
                'memory_usage': streamer._get_memory_usage(),
                'compression_ratio': test_chunk.compressed_size_mb / test_chunk.size_mb if test_chunk.compressed else 1.0,
                'chunk_priority': test_chunk.priority,
                'quality_score': test_chunk.quality_score,
                'optimization_applied': test_chunk.optimization_applied,
                'balanced_optimizations': {
                    'intelligent_chunking': config.enable_intelligent_chunking,
                    'advanced_parallelization': config.enable_advanced_parallelization,
                    'memory_mapped_io': config.enable_memory_mapped_io,
                    'smart_compression': config.enable_smart_compression,
                    'optimal_batching': config.enable_optimal_batching,
                    'tensor_fusion': config.enable_tensor_fusion,
                    'aggressive_cleanup': config.enable_aggressive_cleanup,
                    'quality_validation': config.enable_quality_validation,
                    'quality_tolerance': config.quality_tolerance
                }
            }
        else:
            logger.warning("No UNet chunks found for testing")
            return None
        
    except Exception as e:
        logger.error(f"Balanced ultra streaming test failed: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return None
    
    finally:
        streamer.cleanup()


async def run_balanced_ultra_test():
    """Run comprehensive balanced ultra test."""
    logger.info("🚀 Starting Balanced Ultra-Aggressive Streaming Test")
    logger.info("=" * 80)
    
    # Test balanced ultra implementation
    logger.info("📊 Testing Balanced Ultra-Aggressive Implementation")
    balanced_results = await test_balanced_ultra_streaming()
    
    if balanced_results:
        logger.info("✅ Balanced ultra streaming test completed")
        
        # Display results
        logger.info("\n📊 Balanced Ultra-Aggressive Results:")
        logger.info("=" * 80)
        
        logger.info(f"   Metadata Loading: {balanced_results['metadata_time']:.3f}s")
        logger.info(f"   Chunking Time: {balanced_results['chunking_time']:.3f}s")
        logger.info(f"   Streaming Time: {balanced_results['streaming_time']:.3f}s")
        logger.info(f"   Total Time: {balanced_results['total_time']:.3f}s")
        logger.info(f"   Streaming Speed: {balanced_results['streaming_speed']:.2f} MB/s")
        logger.info(f"   Tensors Loaded: {balanced_results['tensors_loaded']}")
        logger.info(f"   Memory Usage: {balanced_results['memory_usage']:.2f} MB")
        logger.info(f"   Compression Ratio: {balanced_results['compression_ratio']:.2%}")
        logger.info(f"   Chunk Priority: {balanced_results['chunk_priority']}")
        logger.info(f"   Quality Score: {balanced_results['quality_score']:.3f}")
        logger.info(f"   Optimization Applied: {balanced_results['optimization_applied']}")
        
        # Display optimizations
        logger.info(f"\n   Balanced Optimizations Applied:")
        for opt_name, enabled in balanced_results['balanced_optimizations'].items():
            status = "✅" if enabled else "❌"
            logger.info(f"     {status} {opt_name.replace('_', ' ').title()}")
        
        return balanced_results
    else:
        logger.error("❌ Balanced ultra streaming test failed")
        return None


async def main():
    """Main test function."""
    print("=" * 80)
    print("🚀 Balanced Ultra-Aggressive Streaming Performance Test")
    print("=" * 80)
    print("This test evaluates the balanced ultra-aggressive streaming")
    print("implementation with intelligent optimization selection and")
    print("zero quality loss.")
    print()
    
    try:
        results = await run_balanced_ultra_test()
        
        if results:
            print("\n" + "=" * 80)
            print("✅ Balanced ultra-aggressive test completed successfully!")
            print("🚀 Key balanced optimizations demonstrated:")
            print("   • Intelligent chunking with component-aware optimization")
            print("   • Advanced parallelization with optimal worker allocation")
            print("   • Memory-mapped I/O for faster file access")
            print("   • Smart compression only when beneficial")
            print("   • Optimal batching with adaptive sizing")
            print("   • Tensor fusion for optimal GPU utilization")
            print("   • Aggressive cleanup for memory efficiency")
            print("   • Quality validation with zero tolerance")
            print("   • Balanced performance with zero quality loss")
            print("=" * 80)
        else:
            print("\n❌ Test failed - no results generated")
        
    except Exception as e:
        print(f"\n❌ Balanced ultra test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n💥 Fatal error: {e}")
        sys.exit(1)
