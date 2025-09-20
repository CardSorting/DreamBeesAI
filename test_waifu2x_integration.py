#!/usr/bin/env python3
"""
Test Script for Waifu2x Integration
==================================

Test the waifu2x integration with the production pipeline.
"""

import asyncio
import logging
from pathlib import Path
from PIL import Image
import sys

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from production_pipeline import ProductionDiffusionPipeline
from waifu2x_processor import Waifu2xProcessor
from waifu2x_config import get_waifu2x_config

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_waifu2x_processor():
    """Test the Waifu2xProcessor class."""
    logger.info("🧪 Testing Waifu2xProcessor...")
    
    processor = Waifu2xProcessor()
    status = processor.get_status()
    
    logger.info(f"Waifu2x status: {status}")
    
    if not status['available']:
        logger.warning("⚠️  Waifu2x processor not available - skipping processor test")
        return False
    
    # Create a test image
    test_image = Image.new('RGB', (256, 256), color='red')
    
    try:
        # Test upscaling
        logger.info("Testing image upscaling...")
        enhanced_image, metadata = await processor.upscale_image(
            test_image,
            scale=2.0,
            style="art"
        )
        
        logger.info(f"Upscaling result: {metadata}")
        
        if metadata.get('enhancement_applied', False):
            logger.info("✅ Waifu2x upscaling test passed")
            return True
        else:
            logger.warning(f"⚠️  Waifu2x upscaling failed: {metadata.get('reason', 'unknown')}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Waifu2x processor test failed: {e}")
        return False
    
    finally:
        processor.cleanup()

async def test_pipeline_integration():
    """Test the pipeline integration."""
    logger.info("🧪 Testing pipeline integration...")
    
    try:
        # Initialize pipeline with waifu2x enabled
        pipeline = ProductionDiffusionPipeline(enable_waifu2x=True)
        
        # Check if waifu2x is available
        if not pipeline.enable_waifu2x:
            logger.warning("⚠️  Waifu2x not available in pipeline - skipping integration test")
            return False
        
        logger.info("✅ Pipeline initialized with waifu2x support")
        
        # Cleanup
        pipeline.cleanup()
        return True
        
    except Exception as e:
        logger.error(f"❌ Pipeline integration test failed: {e}")
        return False

async def test_configuration():
    """Test the configuration system."""
    logger.info("🧪 Testing configuration system...")
    
    try:
        config = get_waifu2x_config()
        
        # Test basic configuration
        enabled = config.is_enabled()
        logger.info(f"Waifu2x enabled: {enabled}")
        
        # Test default settings
        art_settings = config.get_default_settings("art")
        photo_settings = config.get_default_settings("photo")
        
        logger.info(f"Art settings: {art_settings}")
        logger.info(f"Photo settings: {photo_settings}")
        
        # Test performance limits
        should_apply = config.should_apply_enhancement(512, 512, 1024)
        logger.info(f"Should apply enhancement for 512x512: {should_apply}")
        
        should_not_apply = config.should_apply_enhancement(4096, 4096, 16384)
        logger.info(f"Should apply enhancement for 4096x4096: {should_not_apply}")
        
        logger.info("✅ Configuration system test passed")
        return True
        
    except Exception as e:
        logger.error(f"❌ Configuration test failed: {e}")
        return False

async def main():
    """Run all tests."""
    logger.info("🚀 Starting waifu2x integration tests...")
    
    tests = [
        ("Configuration System", test_configuration),
        ("Waifu2x Processor", test_waifu2x_processor),
        ("Pipeline Integration", test_pipeline_integration),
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
