#!/usr/bin/env python3
"""
Quick Debug Fix for UNet Forward Pass
===================================

This script provides a minimal fix for the UNet forward pass issue.
"""

import torch
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def quick_test():
    """Quick test of compressed model with minimal setup."""
    logger.info("🔧 Quick debug test...")
    
    try:
        from diffusers import UNet2DConditionModel, AutoencoderKL
        
        # Load compressed components
        logger.info("Loading compressed components...")
        
        # Load UNet
        unet = UNet2DConditionModel.from_pretrained(
            "/Users/bozoegg/Desktop/async/compressed_diffusers_model",
            subfolder="unet",
            torch_dtype=torch.float32,  # Use float32 to avoid precision issues
            device_map="cpu"  # Force CPU to avoid meta tensor issues
        )
        
        # Load VAE
        vae = AutoencoderKL.from_pretrained(
            "/Users/bozoegg/Desktop/async/compressed_diffusers_model",
            subfolder="vae",
            torch_dtype=torch.float32,
            device_map="cpu"
        )
        
        logger.info("✅ Components loaded successfully")
        
        # Create minimal test inputs
        device = "cpu"
        batch_size = 1
        
        # Create test inputs
        sample = torch.randn(batch_size, 4, 128, 128, device=device, dtype=torch.float32)
        timestep = torch.tensor([500], device=device)
        encoder_hidden_states = torch.randn(batch_size, 77, 2048, device=device, dtype=torch.float32)
        
        # For SDXL, create minimal added conditioning
        added_cond_kwargs = {
            "text_embeds": torch.randn(batch_size, 1280, device=device, dtype=torch.float32),
            "time_ids": torch.tensor([[1024, 1024, 0, 0, 1024, 1024]], device=device, dtype=torch.float32)
        }
        
        logger.info(f"Test inputs created:")
        logger.info(f"  Sample: {sample.shape}")
        logger.info(f"  Timestep: {timestep.shape}")
        logger.info(f"  Encoder hidden states: {encoder_hidden_states.shape}")
        logger.info(f"  Text embeds: {added_cond_kwargs['text_embeds'].shape}")
        logger.info(f"  Time IDs: {added_cond_kwargs['time_ids'].shape}")
        
        # Test UNet forward pass
        logger.info("Testing UNet forward pass...")
        
        with torch.no_grad():
            noise_pred = unet(
                sample,
                timestep,
                encoder_hidden_states=encoder_hidden_states,
                added_cond_kwargs=added_cond_kwargs,
                return_dict=False
            )[0]
        
        logger.info(f"✅ UNet forward pass successful: {noise_pred.shape}")
        
        # Test VAE decoding
        logger.info("Testing VAE decoding...")
        
        # Create test latent
        test_latent = torch.randn(batch_size, 4, 128, 128, device=device, dtype=torch.float32)
        
        with torch.no_grad():
            decoded = vae.decode(test_latent, return_dict=False)[0]
        
        logger.info(f"✅ VAE decoding successful: {decoded.shape}")
        
        # Convert to image and save
        image = (decoded / 2 + 0.5).clamp(0, 1)
        image = image.cpu().permute(0, 2, 3, 1).numpy()
        image = (image * 255).round().astype("uint8")
        
        from PIL import Image
        pil_image = Image.fromarray(image[0])
        
        output_path = "/Users/bozoegg/Desktop/async/quick_debug_success.png"
        pil_image.save(output_path)
        
        logger.info(f"✅ Test image saved to: {output_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Quick test failed: {e}")
        return False

def main():
    """Main function."""
    logger.info("🔍 Quick Debug Fix for UNet Forward Pass")
    
    success = quick_test()
    
    if success:
        logger.info("🎉 SUCCESS! UNet forward pass fixed!")
        logger.info("🚀 Compressed SDXL model is working with diffusers!")
    else:
        logger.error("❌ Quick debug failed")

if __name__ == "__main__":
    main()
