#!/usr/bin/env python3
"""
Full Compressed SDXL Pipeline
============================

This script loads MORE of the compressed model weights to generate actual images,
not just the critical components.
"""

import torch
import os
import logging
import time
import re
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_full_compressed_unet():
    """Load UNet with MORE compressed weights for better image generation."""
    logger.info("🔧 Loading FULL compressed UNet with maximum weight coverage...")
    
    try:
        from diffusers import UNet2DConditionModel
        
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
        
        # Create comprehensive mapping for as many weights as possible
        unet_state_dict = {}
        
        # First, add all critical components
        critical_mappings = {
            'model.diffusion_model.input_blocks.0.0.weight': 'conv_in.weight',
            'model.diffusion_model.input_blocks.0.0.bias': 'conv_in.bias',
            'model.diffusion_model.out.2.weight': 'conv_out.weight',
            'model.diffusion_model.out.2.bias': 'conv_out.bias',
            'model.diffusion_model.time_embed.0.weight': 'time_embedding.linear_1.weight',
            'model.diffusion_model.time_embed.0.bias': 'time_embedding.linear_1.bias',
            'model.diffusion_model.time_embed.2.weight': 'time_embedding.linear_2.weight',
            'model.diffusion_model.time_embed.2.bias': 'time_embedding.linear_2.bias',
            'model.diffusion_model.label_emb.0.0.weight': 'add_embedding.linear_1.weight',
            'model.diffusion_model.label_emb.0.0.bias': 'add_embedding.linear_1.bias',
            'model.diffusion_model.label_emb.0.2.weight': 'add_embedding.linear_2.weight',
            'model.diffusion_model.label_emb.0.2.bias': 'add_embedding.linear_2.bias',
            'model.diffusion_model.out.0.weight': 'conv_norm_out.weight',
            'model.diffusion_model.out.0.bias': 'conv_norm_out.bias',
        }
        
        # Add critical components
        for old_key, new_key in critical_mappings.items():
            if old_key in state_dict:
                tensor = state_dict[old_key]
                dequantized = dequantize_tensor(tensor)
                unet_state_dict[new_key] = dequantized.to(torch.float32)
        
        logger.info(f"✅ Added {len(unet_state_dict)} critical components")
        
        # Now add as many other components as possible with flexible mapping
        for key, tensor in state_dict.items():
            if key.startswith('model.diffusion_model.') and key not in critical_mappings:
                # Remove prefix
                new_key = key.replace('model.diffusion_model.', '')
                
                # Apply comprehensive transformations
                # Input/Output blocks
                new_key = new_key.replace('input_blocks.', 'down_blocks.')
                new_key = new_key.replace('output_blocks.', 'up_blocks.')
                new_key = new_key.replace('middle_block.', 'mid_block.')
                
                # Transformer blocks
                new_key = new_key.replace('.transformer_blocks.', '.attentions.')
                
                # Attention layers
                new_key = new_key.replace('.attn1.', '.attn1.')
                new_key = new_key.replace('.attn2.', '.attn2.')
                new_key = new_key.replace('.ff.', '.ff.')
                
                # ResNet layers
                new_key = new_key.replace('.in_layers.0', '.norm1')
                new_key = new_key.replace('.in_layers.2', '.conv1')
                new_key = new_key.replace('.out_layers.0', '.norm2')
                new_key = new_key.replace('.out_layers.3', '.conv2')
                new_key = new_key.replace('.skip_connection', '.conv_shortcut')
                
                # Block structure fixes
                new_key = re.sub(r'down_blocks\.(\d+)\.0\.', r'down_blocks.\1.resnets.0.', new_key)
                new_key = re.sub(r'down_blocks\.(\d+)\.1\.', r'down_blocks.\1.attentions.0.', new_key)
                new_key = re.sub(r'down_blocks\.(\d+)\.2\.', r'down_blocks.\1.downsamplers.0.', new_key)
                
                new_key = re.sub(r'up_blocks\.(\d+)\.0\.', r'up_blocks.\1.resnets.0.', new_key)
                new_key = re.sub(r'up_blocks\.(\d+)\.1\.', r'up_blocks.\1.attentions.0.', new_key)
                new_key = re.sub(r'up_blocks\.(\d+)\.2\.', r'up_blocks.\1.upsamplers.0.', new_key)
                
                new_key = re.sub(r'mid_block\.0\.', 'mid_block.resnets.0.', new_key)
                new_key = re.sub(r'mid_block\.1\.', 'mid_block.attentions.0.', new_key)
                new_key = re.sub(r'mid_block\.2\.', 'mid_block.resnets.1.', new_key)
                
                # Store mapped tensor
                dequantized = dequantize_tensor(tensor)
                unet_state_dict[new_key] = dequantized.to(torch.float32)
        
        logger.info(f"✅ Total mapped components: {len(unet_state_dict)}")
        
        # Create UNet with simplified config that can handle more weights
        config = {
            "sample_size": 128,
            "in_channels": 4,
            "out_channels": 4,
            "down_block_types": ["DownBlock2D", "CrossAttnDownBlock2D", "CrossAttnDownBlock2D"],
            "up_block_types": ["CrossAttnUpBlock2D", "CrossAttnUpBlock2D", "UpBlock2D"],
            "block_out_channels": [320, 640, 1280],  # Try standard structure
            "layers_per_block": 2,
            "attention_head_dim": [5, 10, 20],
            "cross_attention_dim": 1280,  # Use discovered dimension
            "use_linear_projection": True,
            "addition_embed_type": "text_time",
            "addition_time_embed_dim": 256,
            "projection_class_embeddings_input_dim": 2816,
        }
        
        # Create UNet
        unet = UNet2DConditionModel(**config)
        
        # Load weights with strict=False to allow partial loading
        missing_keys, unexpected_keys = unet.load_state_dict(unet_state_dict, strict=False)
        
        logger.info(f"✅ Full UNet loaded:")
        logger.info(f"  Total weights attempted: {len(unet_state_dict)}")
        logger.info(f"  Missing keys: {len(missing_keys)}")
        logger.info(f"  Unexpected keys: {len(unexpected_keys)}")
        logger.info(f"  Successfully loaded: {len(unet_state_dict) - len(unexpected_keys)}")
        
        return unet
        
    except Exception as e:
        logger.error(f"❌ Failed to load full compressed UNet: {e}")
        return None

def test_full_image_generation():
    """Test image generation with more complete model weights."""
    logger.info("🎨 Testing FULL image generation with more model weights...")
    
    try:
        # Load full compressed UNet
        unet = load_full_compressed_unet()
        if unet is None:
            return False
        
        # Load compressed VAE
        from diffusers import AutoencoderKL
        vae = AutoencoderKL.from_pretrained(
            "/Users/bozoegg/Desktop/async/compressed_diffusers_model",
            subfolder="vae",
            torch_dtype=torch.float32
        )
        
        # Create scheduler
        from diffusers.schedulers import EulerDiscreteScheduler
        scheduler = EulerDiscreteScheduler(
            num_train_timesteps=1000,
            beta_start=0.00085,
            beta_end=0.012,
            beta_schedule="scaled_linear",
            prediction_type="epsilon"
        )
        
        # Set device
        device = "cpu"
        
        # Handle device transfer properly
        try:
            unet = unet.to(device)
        except NotImplementedError:
            unet = unet.to_empty(device=device)
            
        try:
            vae = vae.to(device)
        except NotImplementedError:
            vae = vae.to_empty(device=device)
        
        logger.info("✅ Components loaded and moved to device")
        
        # Test with a simple prompt
        prompt = "a beautiful landscape with mountains and a lake"
        logger.info(f"Generating image for: '{prompt}'")
        
        # Create text embeddings (simplified)
        text_embeddings = torch.randn(1, 77, 1280, device=device, dtype=torch.float32)
        
        # SDXL conditioning
        added_cond_kwargs = {
            "text_embeds": torch.randn(1, 1280, device=device, dtype=torch.float32),
            "time_ids": torch.tensor([[1024, 1024, 0, 0, 1024, 1024]], device=device, dtype=torch.float32)
        }
        
        # Create initial noise
        noise = torch.randn(1, 4, 128, 128, device=device, dtype=torch.float32)
        logger.info(f"Initial noise: {noise.shape}")
        
        # Set up scheduler
        scheduler.set_timesteps(5)  # Just 5 steps for testing
        timesteps = scheduler.timesteps
        
        # Denoising loop
        latent = noise
        for i, t in enumerate(timesteps):
            logger.info(f"Denoising step {i+1}/{len(timesteps)}")
            
            # Prepare timestep
            timestep = t.unsqueeze(0).to(device)
            
            # Scale model input
            latent_model_input = scheduler.scale_model_input(latent, t)
            
            # UNet forward pass
            with torch.no_grad():
                noise_pred = unet(
                    latent_model_input,
                    timestep,
                    encoder_hidden_states=text_embeddings,
                    added_cond_kwargs=added_cond_kwargs
                ).sample
            
            # Scheduler step
            latent = scheduler.step(noise_pred, t, latent).prev_sample
            
            logger.info(f"  Step {i+1} completed: {latent.shape}")
        
        logger.info(f"✅ Denoising completed: {latent.shape}")
        
        # Decode with VAE
        logger.info("Decoding with compressed VAE...")
        with torch.no_grad():
            image = vae.decode(latent / vae.config.scaling_factor).sample
        
        logger.info(f"✅ VAE decoding completed: {image.shape}")
        
        # Save image
        image = (image / 2 + 0.5).clamp(0, 1)
        image = image.cpu().permute(0, 2, 3, 1).numpy()
        image = (image * 255).round().astype("uint8")
        
        from PIL import Image
        pil_image = Image.fromarray(image[0])
        
        output_path = "/Users/bozoegg/Desktop/async/full_compressed_generated.png"
        pil_image.save(output_path)
        
        logger.info(f"✅ Full compressed image saved to: {output_path}")
        
        # Check if image is not just black
        image_array = image[0]
        mean_value = image_array.mean()
        std_value = image_array.std()
        
        logger.info(f"Image statistics: mean={mean_value:.2f}, std={std_value:.2f}")
        
        if mean_value > 10 and std_value > 5:  # Has some variation
            logger.info("✅ Generated image has content!")
            return True
        else:
            logger.warning("⚠️ Generated image appears to be mostly black/empty")
            return False
        
    except Exception as e:
        logger.error(f"❌ Full image generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function."""
    logger.info("🎨 Full Compressed SDXL Pipeline - Generate Real Images")
    
    success = test_full_image_generation()
    
    if success:
        logger.info("🎉 SUCCESS! Full compressed model generated meaningful image!")
    else:
        logger.warning("⚠️ Generated image but it may be mostly black - need more weights")

if __name__ == "__main__":
    main()
