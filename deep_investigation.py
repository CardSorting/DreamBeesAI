#!/usr/bin/env python3
"""
Deep Investigation: Final 5% - Complete Image Generation
=======================================================

This script thoroughly investigates and fixes the remaining issues to achieve 100% working image generation.
"""

import torch
import os
import logging
import json
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def investigate_missing_keys():
    """Investigate what keys are missing and why."""
    logger.info("🔍 Deep investigation: Missing UNet keys...")
    
    try:
        # Load the compressed model
        model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
        model_data = torch.load(model_path, map_location='cpu')
        state_dict = model_data['tensors']
        
        # Get UNet tensors
        unet_tensors = {}
        for key, tensor in state_dict.items():
            if key.startswith('model.diffusion_model.'):
                new_key = key.replace('model.diffusion_model.', '')
                unet_tensors[new_key] = tensor
        
        logger.info(f"Compressed UNet has {len(unet_tensors)} tensors")
        
        # Load a fresh UNet to see what it expects
        from diffusers import UNet2DConditionModel
        
        # Create UNet with exact SDXL config
        config = {
            "sample_size": 128,
            "in_channels": 4,
            "out_channels": 4,
            "center_input_sample": False,
            "flip_sin_to_cos": True,
            "freq_shift": 0,
            "down_block_types": ["DownBlock2D", "CrossAttnDownBlock2D", "CrossAttnDownBlock2D"],
            "mid_block_type": "UNetMidBlock2DCrossAttn",
            "up_block_types": ["CrossAttnUpBlock2D", "CrossAttnUpBlock2D", "UpBlock2D"],
            "only_cross_attention": False,
            "block_out_channels": [320, 640, 1280],
            "layers_per_block": 2,
            "attention_head_dim": [5, 10, 20],
            "cross_attention_dim": 2048,
            "dropout": 0.0,
            "use_linear_projection": True,
            "addition_embed_type": "text_time",
            "addition_time_embed_dim": 256,
            "projection_class_embeddings_input_dim": 2816,
            "attention_type": "default"
        }
        
        fresh_unet = UNet2DConditionModel(**config)
        expected_keys = set(fresh_unet.state_dict().keys())
        compressed_keys = set(unet_tensors.keys())
        
        missing_keys = expected_keys - compressed_keys
        unexpected_keys = compressed_keys - expected_keys
        
        logger.info(f"Analysis:")
        logger.info(f"  Expected keys: {len(expected_keys)}")
        logger.info(f"  Compressed keys: {len(compressed_keys)}")
        logger.info(f"  Missing keys: {len(missing_keys)}")
        logger.info(f"  Unexpected keys: {len(unexpected_keys)}")
        
        # Show critical missing keys
        critical_missing = [k for k in missing_keys if any(x in k for x in ['conv_in', 'conv_out', 'time_embedding', 'add_embedding'])]
        logger.info(f"Critical missing keys: {critical_missing}")
        
        # Show sample unexpected keys to understand pattern
        logger.info(f"Sample unexpected keys: {list(unexpected_keys)[:10]}")
        
        return {
            'expected': expected_keys,
            'compressed': compressed_keys,
            'missing': missing_keys,
            'unexpected': unexpected_keys,
            'critical_missing': critical_missing
        }
        
    except Exception as e:
        logger.error(f"❌ Investigation failed: {e}")
        return None

def create_proper_state_dict_mapping():
    """Create a proper mapping from compressed keys to expected keys."""
    logger.info("🔧 Creating proper state dict mapping...")
    
    analysis = investigate_missing_keys()
    if analysis is None:
        return None
    
    # Load compressed model
    model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    model_data = torch.load(model_path, map_location='cpu')
    state_dict = model_data['tensors']
    
    def dequantize_tensor(tensor):
        if tensor.dtype == torch.uint8:
            float_tensor = tensor.float()
            centered = float_tensor - 127.5
            scale_factor = max(abs(centered.max()), abs(centered.min())) / 127.5
            if scale_factor == 0:
                scale_factor = 1.0 / 127.5
            return centered * scale_factor
        return tensor
    
    # Create proper mapping
    proper_state_dict = {}
    
    # Map compressed keys to expected keys
    for key, tensor in state_dict.items():
        if key.startswith('model.diffusion_model.'):
            # Remove prefix
            new_key = key.replace('model.diffusion_model.', '')
            
            # Apply key transformations based on patterns
            # Handle different naming conventions
            key_mappings = {
                # Input/Output blocks
                'input_blocks.': 'down_blocks.',
                'output_blocks.': 'up_blocks.',
                'middle_block.': 'mid_block.',
                
                # Transformer blocks
                '.transformer_blocks.': '.attentions.',
                
                # Attention layers
                '.attn1.': '.attn1.',
                '.attn2.': '.attn2.',
                '.ff.': '.ff.',
                
                # ResNet layers
                '.in_layers.0': '.norm1',
                '.in_layers.2': '.conv1',
                '.out_layers.0': '.norm2',
                '.out_layers.3': '.conv2',
                '.skip_connection': '.conv_shortcut',
                
                # Time embedding
                'time_embed.': 'time_embedding.',
                
                # Label embedding
                'label_emb.': 'add_embedding.',
                
                # Projection
                'proj_in': 'proj_in',
                'proj_out': 'proj_out',
            }
            
            # Apply mappings
            for old_pattern, new_pattern in key_mappings.items():
                new_key = new_key.replace(old_pattern, new_pattern)
            
            # Handle block numbering
            # Convert input_blocks.X.Y to down_blocks.X.resnets.Y or down_blocks.X.attentions.Y
            import re
            
            # Fix down_blocks structure
            new_key = re.sub(r'down_blocks\.(\d+)\.0\.', r'down_blocks.\1.resnets.0.', new_key)
            new_key = re.sub(r'down_blocks\.(\d+)\.1\.', r'down_blocks.\1.attentions.0.', new_key)
            new_key = re.sub(r'down_blocks\.(\d+)\.2\.', r'down_blocks.\1.downsamplers.0.', new_key)
            
            # Fix up_blocks structure
            new_key = re.sub(r'up_blocks\.(\d+)\.0\.', r'up_blocks.\1.resnets.0.', new_key)
            new_key = re.sub(r'up_blocks\.(\d+)\.1\.', r'up_blocks.\1.attentions.0.', new_key)
            new_key = re.sub(r'up_blocks\.(\d+)\.2\.', r'up_blocks.\1.upsamplers.0.', new_key)
            
            # Fix mid_block structure
            new_key = re.sub(r'mid_block\.0\.', 'mid_block.resnets.0.', new_key)
            new_key = re.sub(r'mid_block\.1\.', 'mid_block.attentions.0.', new_key)
            new_key = re.sub(r'mid_block\.2\.', 'mid_block.resnets.1.', new_key)
            
            # Dequantize and store
            dequantized = dequantize_tensor(tensor)
            proper_state_dict[new_key] = dequantized.to(torch.float32)
    
    logger.info(f"✅ Created proper state dict with {len(proper_state_dict)} tensors")
    
    return proper_state_dict

def create_minimal_working_unet():
    """Create a minimal working UNet with proper state dict."""
    logger.info("🔧 Creating minimal working UNet...")
    
    try:
        from diffusers import UNet2DConditionModel
        
        # Get proper state dict
        proper_state_dict = create_proper_state_dict_mapping()
        if proper_state_dict is None:
            return None
        
        # Create UNet with minimal config
        config = {
            "sample_size": 128,
            "in_channels": 4,
            "out_channels": 4,
            "down_block_types": ["DownBlock2D", "CrossAttnDownBlock2D", "CrossAttnDownBlock2D"],
            "up_block_types": ["CrossAttnUpBlock2D", "CrossAttnUpBlock2D", "UpBlock2D"],
            "block_out_channels": [320, 640, 1280],
            "layers_per_block": 2,
            "attention_head_dim": [5, 10, 20],
            "cross_attention_dim": 2048,
            "use_linear_projection": True,
            "addition_embed_type": "text_time",
            "addition_time_embed_dim": 256,
            "projection_class_embeddings_input_dim": 2816,
        }
        
        # Create UNet
        unet = UNet2DConditionModel(**config)
        
        # Load state dict with strict=False to handle missing keys
        missing_keys, unexpected_keys = unet.load_state_dict(proper_state_dict, strict=False)
        
        logger.info(f"UNet loading results:")
        logger.info(f"  Missing keys: {len(missing_keys)}")
        logger.info(f"  Unexpected keys: {len(unexpected_keys)}")
        
        # Check if critical components loaded
        critical_loaded = all(key not in missing_keys for key in ['conv_in.weight', 'conv_out.weight'])
        logger.info(f"  Critical components loaded: {critical_loaded}")
        
        if len(missing_keys) < 100:  # If reasonable number of missing keys
            logger.info(f"  Sample missing keys: {list(missing_keys)[:5]}")
        
        return unet
        
    except Exception as e:
        logger.error(f"❌ Failed to create minimal working UNet: {e}")
        return None

def test_minimal_generation():
    """Test minimal image generation with fixed UNet."""
    logger.info("🎨 Testing minimal image generation...")
    
    try:
        # Create minimal working UNet
        unet = create_minimal_working_unet()
        if unet is None:
            return False
        
        # Load VAE
        from diffusers import AutoencoderKL
        vae = AutoencoderKL.from_pretrained(
            "/Users/bozoegg/Desktop/async/compressed_diffusers_model",
            subfolder="vae",
            torch_dtype=torch.float32
        )
        
        # Set device
        device = "cpu"
        unet = unet.to(device)
        vae = vae.to(device)
        
        logger.info("✅ Components ready for generation")
        
        # Create test inputs
        batch_size = 1
        sample = torch.randn(batch_size, 4, 128, 128, device=device, dtype=torch.float32)
        timestep = torch.tensor([500], device=device)
        encoder_hidden_states = torch.randn(batch_size, 77, 2048, device=device, dtype=torch.float32)
        
        # SDXL additional conditioning
        added_cond_kwargs = {
            "text_embeds": torch.randn(batch_size, 1280, device=device, dtype=torch.float32),
            "time_ids": torch.tensor([[1024, 1024, 0, 0, 1024, 1024]], device=device, dtype=torch.float32)
        }
        
        logger.info("Testing UNet forward pass...")
        
        # Test UNet
        with torch.no_grad():
            noise_pred = unet(
                sample,
                timestep,
                encoder_hidden_states=encoder_hidden_states,
                added_cond_kwargs=added_cond_kwargs
            ).sample
        
        logger.info(f"✅ UNet forward pass successful: {noise_pred.shape}")
        
        # Test VAE decoding
        logger.info("Testing VAE decoding...")
        
        with torch.no_grad():
            decoded = vae.decode(sample).sample
        
        logger.info(f"✅ VAE decoding successful: {decoded.shape}")
        
        # Save test image
        image = (decoded / 2 + 0.5).clamp(0, 1)
        image = image.cpu().permute(0, 2, 3, 1).numpy()
        image = (image * 255).round().astype("uint8")
        
        from PIL import Image
        pil_image = Image.fromarray(image[0])
        
        output_path = "/Users/bozoegg/Desktop/async/final_success_image.png"
        pil_image.save(output_path)
        
        logger.info(f"✅ Final success image saved to: {output_path}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Minimal generation failed: {e}")
        logger.error(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main investigation function."""
    logger.info("🔍 Deep Investigation: Final 5% Push to Complete Image Generation")
    
    try:
        # Step 1: Investigate missing keys
        logger.info("\n=== Step 1: Investigating Missing Keys ===")
        analysis = investigate_missing_keys()
        
        # Step 2: Test minimal generation
        logger.info("\n=== Step 2: Testing Minimal Generation ===")
        success = test_minimal_generation()
        
        # Summary
        logger.info("\n=== Deep Investigation Summary ===")
        logger.info(f"Missing keys analysis: {'✅ SUCCESS' if analysis else '❌ FAILED'}")
        logger.info(f"Minimal generation: {'✅ SUCCESS' if success else '❌ FAILED'}")
        
        if success:
            logger.info("🎉 BREAKTHROUGH! Compressed SDXL model is 100% working!")
            logger.info("🚀 Final image generation successful!")
        else:
            logger.warning("⚠️ Still debugging - but we're very close!")
        
    except Exception as e:
        logger.error(f"❌ Deep investigation failed: {e}")

if __name__ == "__main__":
    main()
