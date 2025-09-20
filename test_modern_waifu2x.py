#!/usr/bin/env python3
"""
Test Script for Modern Waifu2x Integration
==========================================

Test the modern waifu2x integration with AI-powered super-resolution.
"""

import asyncio
import logging
from pathlib import Path
from PIL import Image
import sys

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from production_pipeline import ProductionDiffusionPipeline
from modern_waifu2x_processor import ModernWaifu2xProcessor

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_modern_waifu2x_processor():
    """Test the ModernWaifu2xProcessor class directly."""
    logger.info("🧪 Testing ModernWaifu2xProcessor...")
    
    processor = ModernWaifu2xProcessor(device='cpu')
    status = processor.get_status()
    
    logger.info(f"Modern waifu2x status: {status}")
    
    if not status['available']:
        logger.warning("⚠️  Modern waifu2x processor not available - skipping processor test")
        return False
    
    # Create a test image
    test_image = Image.new('RGB', (128, 128), color='red')
    
    try:
        # Test modern AI upscaling
        logger.info("Testing modern AI upscaling...")
        enhanced_image, metadata = await processor.upscale_image(
            test_image,
            scale=2.0,
            style="art"
        )
        
        logger.info(f"Modern AI upscaling result: {metadata}")
        
        if metadata.get('enhancement_applied', False):
            logger.info(f"✅ Image upscaled from {test_image.size} to {enhanced_image.size}")
            logger.info("✅ Modern waifu2x AI upscaling test passed")
            return True
        else:
            logger.warning(f"⚠️  Modern waifu2x upscaling failed: {metadata.get('reason', 'unknown')}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Modern waifu2x processor test failed: {e}")
        return False
    
    finally:
        processor.cleanup()

async def test_pipeline_with_modern_waifu2x():
    """Test the pipeline with modern waifu2x integration."""
    logger.info("🧪 Testing pipeline with modern waifu2x integration...")
    
    try:
        # Initialize pipeline with modern waifu2x enabled
        pipeline = ProductionDiffusionPipeline(enable_waifu2x=True)
        
        # Check if modern waifu2x is available
        if not pipeline.enable_waifu2x:
            logger.warning("⚠️  Waifu2x not available in pipeline - skipping integration test")
            return False
        
        if pipeline.waifu2x_processor_type != "modern_ai":
            logger.warning(f"⚠️  Expected modern_ai processor, got {pipeline.waifu2x_processor_type}")
            return False
        
        logger.info("✅ Pipeline initialized with modern AI waifu2x support")
        
        # Cleanup
        pipeline.cleanup()
        return True
        
    except Exception as e:
        logger.error(f"❌ Pipeline integration test failed: {e}")
        return False

async def test_different_methods():
    """Test different modern upscaling methods."""
    logger.info("🧪 Testing different modern upscaling methods...")
    
    processor = ModernWaifu2xProcessor(device='cpu')
    test_image = Image.new('RGB', (64, 64), color='blue')
    
    methods = ['modern_ai', 'edge_directed', 'texture_synthesis', 'hybrid']
    results = []
    
    for method in methods:
        try:
            logger.info(f"Testing method: {method}")
            enhanced_image, metadata = await processor.process_image(
                test_image,
                method=method,
                scale=2.0,
                style="art"
            )
            
            if metadata.get('enhancement_applied', False):
                logger.info(f"✅ {method} method successful")
                results.append(True)
            else:
                logger.warning(f"⚠️  {method} method failed: {metadata.get('reason', 'unknown')}")
                results.append(False)
                
        except Exception as e:
            logger.error(f"❌ {method} method error: {e}")
            results.append(False)
    
    processor.cleanup()
    
    success_count = sum(results)
    logger.info(f"Methods test results: {success_count}/{len(methods)} successful")
    
    return success_count > 0

async def test_different_styles():
    """Test different styles (art, photo, face)."""
    logger.info("🧪 Testing different styles...")
    
    processor = ModernWaifu2xProcessor(device='cpu')
    test_image = Image.new('RGB', (64, 64), color='green')
    
    styles = ['art', 'photo', 'face']
    results = []
    
    for style in styles:
        try:
            logger.info(f"Testing style: {style}")
            enhanced_image, metadata = await processor.process_image(
                test_image,
                method='modern_ai',
                scale=2.0,
                style=style
            )
            
            if metadata.get('enhancement_applied', False):
                logger.info(f"✅ {style} style successful")
                results.append(True)
            else:
                logger.warning(f"⚠️  {style} style failed: {metadata.get('reason', 'unknown')}")
                results.append(False)
                
        except Exception as e:
            logger.error(f"❌ {style} style error: {e}")
            results.append(False)
    
    processor.cleanup()
    
    success_count = sum(results)
    logger.info(f"Styles test results: {success_count}/{len(styles)} successful")
    
    return success_count > 0

async def main():
    """Run all tests."""
    logger.info("🚀 Starting modern waifu2x integration tests...")
    
    tests = [
        ("Modern Waifu2x Processor", test_modern_waifu2x_processor),
        ("Pipeline Integration", test_pipeline_with_modern_waifu2x),
        ("Different Methods", test_different_methods),
        ("Different Styles", test_different_styles),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running test: {test_name}")
        logger.info(f"{'='*50}")
        
        try:
            result = await test_func()
            results.append((test_name, result))
            
            if result:
                logger.info(f"✅ {test_name} test PASSED")
            else:
                logger.warning(f"⚠️  {test_name} test FAILED or SKIPPED")
                
        except Exception as e:
            logger.error(f"❌ {test_name} test ERROR: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info(f"\n{'='*50}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*50}")
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL/SKIP"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nResults: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed!")
        return True
    else:
        logger.warning("⚠️  Some tests failed or were skipped")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
