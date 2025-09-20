#!/usr/bin/env python3
"""
Test the Python-based waifu2x processor directly
"""

import asyncio
import logging
from PIL import Image
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from python_waifu2x_processor import PythonWaifu2xProcessor

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_python_waifu2x():
    """Test the Python waifu2x processor directly."""
    logger.info("🧪 Testing Python waifu2x processor...")
    
    # Create a test image
    test_image = Image.new('RGB', (128, 128), color='red')
    
    processor = PythonWaifu2xProcessor()
    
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
            logger.info(f"✅ Image upscaled from {test_image.size} to {enhanced_image.size}")
            logger.info("✅ Python waifu2x upscaling test passed")
            return True
        else:
            logger.warning(f"⚠️  Python waifu2x upscaling failed: {metadata.get('reason', 'unknown')}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Python waifu2x processor test failed: {e}")
        return False
    
    finally:
        processor.cleanup()

async def main():
    """Run the test."""
    success = await test_python_waifu2x()
    
    if success:
        logger.info("🎉 Python waifu2x processor test PASSED!")
        return True
    else:
        logger.error("❌ Python waifu2x processor test FAILED!")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
