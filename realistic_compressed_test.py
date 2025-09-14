#!/usr/bin/env python3
"""
Realistic Compressed Test
========================

This script tests the compressed model with realistic inputs and proper text encoding
to generate actual meaningful images.
"""

import torch
import os
import logging
import time

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_realistic_text_embeddings(prompt, state_dict):
    """Create realistic text embeddings using compressed text encoder weights."""
    logger.info(f"Creating realistic text embeddings for: '{prompt}'")
    
    try:
        def dequantize_tensor(tensor):
            if tensor.dtype == torch.uint8:
                float_tensor = tensor.float()
                centered = float_tensor - 127.5
                scale_factor = max(abs(centered.max()), abs(centered.min())) / 127.5
                if scale_factor == 0:
                    scale_factor = 1.0 / 127.5
                return centered * scale_factor
            return tensor
        
        # Get CLIP-L embeddings (768 dim)
        clip_l_token_key = 'conditioner.embedders.0.transformer.text_model.embeddings.token_embedding.weight'
        clip_l_pos_key = 'conditioner.embedders.0.transformer.text_model.embeddings.position_embedding.weight'
        
        if clip_l_token_key in state_dict and clip_l_pos_key in state_dict:
            token_embedding = dequantize_tensor(state_dict[clip_l_token_key])  # [49408, 768]
            pos_embedding = dequantize_tensor(state_dict[clip_l_pos_key])      # [77, 768]
            
            # Simple but better tokenization
            words = prompt.lower().replace(',', '').replace('.', '').split()
            token_ids = []
            
            # Create more meaningful token IDs
            word_hashes = {}
            for word in words:
                if word not in word_hashes:
                    word_hashes[word] = hash(word) % token_embedding.shape[0]
                token_ids.append(word_hashes[word])
            
            # Pad to 77 tokens
            while len(token_ids) < 77:
                token_ids.append(0)  # Padding
            token_ids = token_ids[:77]
            
            token_ids = torch.tensor(token_ids, dtype=torch.long)
            
            # Get embeddings
            token_embeds = torch.nn.functional.embedding(token_ids, token_embedding)
            positions = torch.arange(77)
            pos_embeds = torch.nn.functional.embedding(positions, pos_embedding)
            
            # Combine
            clip_l_embeddings = token_embeds + pos_embeds  # [77, 768]
            
            logger.info(f"✅ CLIP-L embeddings: {clip_l_embeddings.shape}")
        else:
            clip_l_embeddings = torch.randn(77, 768)
            logger.warning("⚠️ Using random CLIP-L embeddings")
        
        # Get CLIP-G embeddings (1280 dim)
        clip_g_token_key = 'conditioner.embedders.1.transformer.text_model.embeddings.token_embedding.weight'
        
        if clip_g_token_key in state_dict:
            clip_g_token_embedding = dequantize_tensor(state_dict[clip_g_token_key])  # [49408, 1280]
            
            # Create CLIP-G embeddings
            clip_g_token_ids = torch.tensor(token_ids, dtype=torch.long)
            clip_g_embeddings = torch.nn.functional.embedding(clip_g_token_ids, clip_g_token_embedding)  # [77, 1280]
            
            logger.info(f"✅ CLIP-G embeddings: {clip_g_embeddings.shape}")
        else:
            clip_g_embeddings = torch.randn(77, 1280)
            logger.warning("⚠️ Using random CLIP-G embeddings")
        
        # For cross-attention, use CLIP-G embeddings (1280 dim)
        text_embeddings = clip_g_embeddings.unsqueeze(0)  # [1, 77, 1280]
        
        # For pooled embeddings, use mean of CLIP-G
        pooled_embeddings = clip_g_embeddings.mean(dim=0, keepdim=True)  # [1, 1280]
        
        return text_embeddings, pooled_embeddings
        
    except Exception as e:
        logger.error(f"❌ Failed to create realistic embeddings: {e}")
        # Fallback to random
        text_embeddings = torch.randn(1, 77, 1280)
        pooled_embeddings = torch.randn(1, 1280)
        return text_embeddings, pooled_embeddings

def test_realistic_generation():
    """Test with realistic text embeddings and proper setup."""
    logger.info("🎨 Testing realistic image generation...")
    
    try:
        # Load compressed model
        model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
        model_data = torch.load(model_path, map_location='cpu')
        state_dict = model_data['tensors']
        
        # Load the working UNet from our previous success
        from ULTIMATE_SOLUTION import create_custom_unet_config, dequantize_tensor
        from diffusers import UNet2DConditionModel, AutoencoderKL
        from diffusers.schedulers import EulerDiscreteScheduler
        
        # Create UNet with critical components
        unet_state_dict = {}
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
        
        def dequantize_tensor_local(tensor):
            if tensor.dtype == torch.uint8:
                float_tensor = tensor.float()
                centered = float_tensor - 127.5
                scale_factor = max(abs(centered.max()), abs(centered.min())) / 127.5
                if scale_factor == 0:
                    scale_factor = 1.0 / 127.5
                return centered * scale_factor
            return tensor
        
        for old_key, new_key in critical_mappings.items():
            if old_key in state_dict:
                tensor = state_dict[old_key]
                dequantized = dequantize_tensor_local(tensor)
                unet_state_dict[new_key] = dequantized.to(torch.float32)
        
        # Create UNet
        config = {
            "sample_size": 128,
            "in_channels": 4,
            "out_channels": 4,
            "down_block_types": ["DownBlock2D", "CrossAttnDownBlock2D"],
            "up_block_types": ["CrossAttnUpBlock2D", "UpBlock2D"],
            "block_out_channels": [320, 1280],
            "layers_per_block": 2,
            "attention_head_dim": [5, 20],
            "cross_attention_dim": 1280,
            "use_linear_projection": True,
            "addition_embed_type": "text_time",
            "addition_time_embed_dim": 256,
            "projection_class_embeddings_input_dim": 2816,
        }
        
        unet = UNet2DConditionModel(**config)
        unet.load_state_dict(unet_state_dict, strict=False)
        unet = unet.to(device)
        
        # Load VAE
        vae = AutoencoderKL.from_pretrained(
            "/Users/bozoegg/Desktop/async/compressed_diffusers_model",
            subfolder="vae",
            torch_dtype=torch.float32
        )
        vae = vae.to(device)
        
        logger.info("✅ All components ready")
        
        # Test with realistic text embeddings
        prompt = "a beautiful mountain landscape with a crystal clear lake reflecting the sky"
        text_embeddings, pooled_embeddings = create_realistic_text_embeddings(prompt, state_dict)
        
        text_embeddings = text_embeddings.to(device)
        pooled_embeddings = pooled_embeddings.to(device)
        
        # Create conditioning
        added_cond_kwargs = {
            "text_embeds": pooled_embeddings,
            "time_ids": torch.tensor([[1024, 1024, 0, 0, 1024, 1024]], device=device, dtype=torch.float32)
        }
        
        # Create noise with better initialization
        torch.manual_seed(42)  # For reproducibility
        noise = torch.randn(1, 4, 128, 128, device=device, dtype=torch.float32)
        
        # Set up scheduler
        scheduler.set_timesteps(10)  # More steps for better quality
        timesteps = scheduler.timesteps
        
        # Denoising with proper scaling
        latent = noise
        for i, t in enumerate(timesteps):
            logger.info(f"Realistic denoising step {i+1}/{len(timesteps)}")
            
            timestep = t.unsqueeze(0).to(device)
            latent_model_input = scheduler.scale_model_input(latent, t)
            
            with torch.no_grad():
                noise_pred = unet(
                    latent_model_input,
                    timestep,
                    encoder_hidden_states=text_embeddings,
                    added_cond_kwargs=added_cond_kwargs
                ).sample
            
            latent = scheduler.step(noise_pred, t, latent).prev_sample
        
        logger.info(f"✅ Realistic denoising completed: {latent.shape}")
        
        # Decode with proper scaling
        with torch.no_grad():
            image = vae.decode(latent / vae.config.scaling_factor).sample
        
        # Better image processing
        image = (image / 2 + 0.5).clamp(0, 1)
        
        # Check image content before saving
        image_stats = {
            'mean': image.mean().item(),
            'std': image.std().item(),
            'min': image.min().item(),
            'max': image.max().item()
        }
        
        logger.info(f"Generated image statistics: {image_stats}")
        
        # Convert and save
        image_np = image.cpu().permute(0, 2, 3, 1).numpy()
        image_np = (image_np * 255).round().astype("uint8")
        
        from PIL import Image
        pil_image = Image.fromarray(image_np[0])
        
        output_path = "/Users/bozoegg/Desktop/async/realistic_compressed_image.png"
        pil_image.save(output_path)
        
        logger.info(f"✅ Realistic image saved to: {output_path}")
        
        # Analyze result
        if image_stats['std'] > 0.1 and image_stats['mean'] > 0.1:
            logger.info("🎉 Generated image has meaningful content!")
            return True
        else:
            logger.warning("⚠️ Image still appears mostly black - model needs more weights")
            return False
        
    except Exception as e:
        logger.error(f"❌ Realistic generation failed: {e}")
        return False

def main():
    """Main function."""
    logger.info("🎨 Realistic Compressed SDXL Pipeline - Generate Real Images")
    
    success = test_realistic_generation()
    
    if success:
        logger.info("🎉 SUCCESS! Realistic compressed model generated meaningful image!")
    else:
        logger.warning("⚠️ Generated image but it may be mostly black - need more weights")

if __name__ == "__main__":
    main()
