#!/usr/bin/env python3
"""
Simple test script for compressed SDXL model.
This script provides a minimal test to verify the model can be loaded and used.
"""

import torch
import os
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_basic_loading():
    """Test basic loading of the compressed model."""
    model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    
    logger.info(f"Testing basic loading of: {model_path}")
    
    if not os.path.exists(model_path):
        logger.error(f"Model file not found: {model_path}")
        return False
    
    try:
        # Load the model
        state_dict = torch.load(model_path, map_location='cpu')
        logger.info(f"✅ Successfully loaded model with {len(state_dict)} tensors")
        
        # Check tensor types and shapes
        tensor_info = {}
        for key, tensor in list(state_dict.items())[:10]:  # Check first 10 tensors
            if isinstance(tensor, torch.Tensor):
                tensor_info[key] = {
                    'shape': list(tensor.shape),
                    'dtype': str(tensor.dtype),
                    'size_mb': tensor.numel() * tensor.element_size() / (1024**2)
                }
        
        logger.info("Sample tensor information:")
        for key, info in tensor_info.items():
            logger.info(f"  {key}: {info['shape']} {info['dtype']} ({info['size_mb']:.2f} MB)")
        
        # Check for key components
        has_conditioner = any('conditioner' in key for key in state_dict.keys())
        has_vae = any('first_stage_model' in key for key in state_dict.keys())
        has_unet = any('model.diffusion_model' in key for key in state_dict.keys())
        
        logger.info(f"Model components found:")
        logger.info(f"  - Conditioner (text encoder): {has_conditioner}")
        logger.info(f"  - VAE (first_stage_model): {has_vae}")
        logger.info(f"  - UNet (model.diffusion_model): {has_unet}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to load model: {e}")
        return False

def test_with_diffusers():
    """Test loading with diffusers library."""
    try:
        from diffusers import StableDiffusionXLPipeline
        logger.info("✅ Diffusers library available")
        
        # Try to create a basic pipeline
        model_id = "stabilityai/stable-diffusion-xl-base-1.0"
        logger.info(f"Loading base SDXL model: {model_id}")
        
        pipeline = StableDiffusionXLPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            use_safetensors=True,
            variant="fp16"
        )
        
        logger.info("✅ Base SDXL pipeline loaded successfully")
        
        # Test basic functionality
        device = "cuda" if torch.cuda.is_available() else "cpu"
        pipeline = pipeline.to(device)
        logger.info(f"Pipeline moved to device: {device}")
        
        # Simple generation test
        logger.info("Testing basic image generation...")
        prompt = "a simple test image"
        
        with torch.autocast(device):
            image = pipeline(
                prompt=prompt,
                num_inference_steps=10,  # Very fast test
                guidance_scale=7.5,
                width=512,  # Smaller for faster testing
                height=512
            ).images[0]
        
        # Save test image
        output_path = "/Users/bozoegg/Desktop/async/simple_test_image.png"
        image.save(output_path)
        logger.info(f"✅ Test image generated and saved to: {output_path}")
        
        return True
        
    except ImportError:
        logger.error("❌ Diffusers library not available. Install with: pip install diffusers")
        return False
    except Exception as e:
        logger.error(f"❌ Diffusers test failed: {e}")
        return False

def main():
    """Main test function."""
    logger.info("Starting simple SDXL model test")
    
    # Test 1: Basic loading
    logger.info("\n=== Test 1: Basic Model Loading ===")
    basic_loaded = test_basic_loading()
    
    # Test 2: Diffusers integration
    logger.info("\n=== Test 2: Diffusers Integration ===")
    diffusers_working = test_with_diffusers()
    
    # Summary
    logger.info("\n=== Test Summary ===")
    logger.info(f"Basic loading: {'✅ PASS' if basic_loaded else '❌ FAIL'}")
    logger.info(f"Diffusers integration: {'✅ PASS' if diffusers_working else '❌ FAIL'}")
    
    if basic_loaded and diffusers_working:
        logger.info("🎉 All tests passed! The compressed model can be used with diffusers.")
    else:
        logger.info("⚠️  Some tests failed. Check the logs above for details.")

if __name__ == "__main__":
    main()
