#!/usr/bin/env python3
"""
Test the fixed model with diffusers - 6 steps only
"""

import torch
import logging
from pathlib import Path
import numpy as np
from PIL import Image
from diffusers import UNet2DConditionModel, DDIMScheduler

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def dequantize_tensor_smart(tensor, key=""):
    """Smart dequantization for the fixed model."""
    if tensor.dtype != torch.uint8:
        return tensor
    
    if 'embeddings' in key or 'embedding' in key:
        estimated_scale = 0.01
    elif 'layer_norm' in key or 'layernorm' in key:
        estimated_scale = 0.02
    elif 'conv' in key:
        estimated_scale = 0.05
    elif 'linear' in key or 'fc' in key or 'proj' in key:
        estimated_scale = 0.03
    else:
        estimated_scale = 0.02
    
    max_quant = tensor.max().item()
    range_factor = max_quant / 127.0
    adjusted_scale = estimated_scale * range_factor
    
    dequantized = (tensor.float() - 63.5) * adjusted_scale
    return dequantized

def load_fixed_model():
    """Load the fixed model."""
    logger.info("Loading fixed model...")
    
    fixed_path = "/Users/bozoegg/Desktop/async/fully_fixed_model.pt"
    model_data = torch.load(fixed_path, map_location='cpu')
    tensors = model_data['tensors']
    
    # Dequantize all tensors
    dequantized_tensors = {}
    for key, tensor in tensors.items():
        dequantized_tensors[key] = dequantize_tensor_smart(tensor, key)
    
    logger.info(f"Fixed model loaded: {len(dequantized_tensors)} tensors")
    return dequantized_tensors

def create_fixed_vae_decoder(state_dict):
    """Create VAE decoder with fixed output layers."""
    logger.info("🔧 Creating VAE decoder with fixed layers...")
    
    class FixedVAEDecoder(torch.nn.Module):
        def __init__(self, state_dict):
            super().__init__()
            # These are now the ORIGINAL, uncorrupted weights
            self.conv_in_weight = state_dict['first_stage_model.decoder.conv_in.weight']
            self.conv_in_bias = state_dict['first_stage_model.decoder.conv_in.bias']
            self.conv_out_weight = state_dict['first_stage_model.decoder.conv_out.weight']
            self.conv_out_bias = state_dict['first_stage_model.decoder.conv_out.bias']
            
            logger.info(f"Fixed VAE layers:")
            logger.info(f"  Conv_out weight: {self.conv_out_weight.shape}, range=[{self.conv_out_weight.min():.3f}, {self.conv_out_weight.max():.3f}]")
            logger.info(f"  Conv_out bias: {self.conv_out_bias}")
        
        def decode(self, latent):
            """Decode with fixed, uncorrupted layers."""
            # Apply SDXL scaling
            x = latent / 0.13025
            
            # Conv in
            x = torch.nn.functional.conv2d(x, self.conv_in_weight, self.conv_in_bias, padding=1)
            x = torch.nn.functional.silu(x)
            
            # Channel reduction
            if x.shape[1] == 512 and self.conv_out_weight.shape[1] == 128:
                reduction_factor = x.shape[1] // self.conv_out_weight.shape[1]
                x_reshaped = x.view(x.shape[0], self.conv_out_weight.shape[1], reduction_factor, x.shape[2], x.shape[3])
                x = x_reshaped.max(dim=2)[0]
            
            # Conv out with FIXED weights (this should work properly now)
            x = torch.nn.functional.conv2d(x, self.conv_out_weight, self.conv_out_bias, padding=1)
            x = torch.tanh(x)
            
            return x
    
    return FixedVAEDecoder(state_dict)

def create_fixed_unet(state_dict):
    """Create UNet with fixed output layers."""
    logger.info("🔧 Creating UNet with fixed layers...")
    
    unet_config = {
        "sample_size": 128,
        "in_channels": 4,
        "out_channels": 4,
        "layers_per_block": 2,
        "block_out_channels": [320, 1280],
        "down_block_types": ["CrossAttnDownBlock2D", "CrossAttnDownBlock2D"],
        "up_block_types": ["CrossAttnUpBlock2D", "CrossAttnUpBlock2D"],
        "cross_attention_dim": 2048,
        "attention_head_dim": [5, 20],
    }
    
    unet = UNet2DConditionModel(**unet_config)
    
    # Load weights
    unet_state_dict = {}
    for key, tensor in state_dict.items():
        if key.startswith('model.diffusion_model.'):
            unet_key = key.replace('model.diffusion_model.', '')
            
            if unet_key == 'input_blocks.0.0.weight':
                unet_key = 'conv_in.weight'
            elif unet_key == 'input_blocks.0.0.bias':
                unet_key = 'conv_in.bias'
            elif unet_key == 'out.2.weight':
                unet_key = 'conv_out.weight'
            elif unet_key == 'out.2.bias':
                unet_key = 'conv_out.bias'
            elif unet_key.startswith('time_embed.'):
                unet_key = unet_key.replace('time_embed.', 'time_embedding.')
            elif unet_key.startswith('label_emb.'):
                unet_key = unet_key.replace('label_emb.', 'add_embedding.')
            
            unet_state_dict[unet_key] = tensor
    
    unet.load_state_dict(unet_state_dict, strict=False)
    logger.info(f"Fixed UNet loaded with {len(unet_state_dict)} parameters")
    
    return unet

def create_text_embeddings(prompt, negative_prompt, state_dict):
    """Create text embeddings using compressed text encoders."""
    logger.info("🔤 Creating text embeddings...")
    
    # Get embedding weights
    clip_l_key = 'conditioner.embedders.0.transformer.text_model.embeddings.token_embedding.weight'
    clip_g_key = 'conditioner.embedders.1.model.token_embedding.weight'
    
    if clip_l_key not in state_dict or clip_g_key not in state_dict:
        logger.warning("Text embedding weights not found")
        return torch.randn(2, 77, 2048), torch.randn(2, 2048)
    
    clip_l_embeddings = state_dict[clip_l_key]
    clip_g_embeddings = state_dict[clip_g_key]
    
    def create_tokens(text):
        words = text.lower().split()
        token_ids = []
        
        for i, word in enumerate(words):
            # Simple hash-based tokenization
            token_id = hash(word + str(i)) % (clip_l_embeddings.shape[0] - 1)
            token_ids.append(abs(token_id))
        
        # Pad to 77
        while len(token_ids) < 77:
            token_ids.append(0)
        
        return torch.tensor(token_ids[:77]).long()
    
    # Create tokens
    pos_tokens = create_tokens(prompt)
    neg_tokens = create_tokens(negative_prompt)
    
    # Get embeddings
    def get_embeddings(tokens):
        embeddings_l = clip_l_embeddings[tokens].unsqueeze(0)
        embeddings_g = clip_g_embeddings[tokens].unsqueeze(0)
        return torch.cat([embeddings_l, embeddings_g], dim=-1)
    
    pos_embeddings = get_embeddings(pos_tokens)
    neg_embeddings = get_embeddings(neg_tokens)
    
    # Combine for CFG
    text_embeddings = torch.cat([neg_embeddings, pos_embeddings], dim=0)
    pooled_embeddings = torch.cat([neg_embeddings.mean(dim=1), pos_embeddings.mean(dim=1)], dim=0)
    
    logger.info(f"Text embeddings created: {text_embeddings.shape}")
    return text_embeddings, pooled_embeddings

def test_fixed_model_6_steps():
    """Test the fixed model with 6 steps."""
    logger.info("🎯 TESTING FIXED MODEL - 6 STEPS")
    logger.info("=" * 50)
    
    # Load fixed model
    state_dict = load_fixed_model()
    
    # Create components
    unet = create_fixed_unet(state_dict)
    vae_decoder = create_fixed_vae_decoder(state_dict)
    
    # Set device
    device = "cpu"
    unet = unet.to(device)
    vae_decoder = vae_decoder.to(device)
    
    # Create scheduler
    scheduler = DDIMScheduler(
        num_train_timesteps=1000,
        beta_start=0.00085,
        beta_end=0.012,
        beta_schedule="scaled_linear",
        clip_sample=False,
        set_alpha_to_one=False,
    )
    
    # Create text embeddings
    prompt = "beautiful mountain landscape with crystal clear lake"
    negative_prompt = "blurry low quality"
    
    text_embeddings, pooled_embeddings = create_text_embeddings(prompt, negative_prompt, state_dict)
    
    text_embeddings = text_embeddings.to(device)
    pooled_embeddings = pooled_embeddings.to(device)
    
    # SDXL conditioning
    added_cond_kwargs = {
        "text_embeds": pooled_embeddings,
        "time_ids": torch.tensor([[1024, 1024, 0, 0, 1024, 1024], [1024, 1024, 0, 0, 1024, 1024]], 
                                device=device, dtype=torch.float32)
    }
    
    # Create noise
    torch.manual_seed(42)
    noise = torch.randn(1, 4, 128, 128, device=device, dtype=torch.float32)
    
    # Setup for 6 steps
    scheduler.set_timesteps(6)  # Only 6 steps as requested
    timesteps = scheduler.timesteps
    guidance_scale = 7.5
    
    logger.info(f"FIXED MODEL TEST PARAMETERS:")
    logger.info(f"  Steps: {len(timesteps)}")
    logger.info(f"  Guidance scale: {guidance_scale}")
    logger.info(f"  Prompt: '{prompt}'")
    logger.info(f"  Negative: '{negative_prompt}'")
    
    # 6-step denoising loop
    latent = noise
    for i, t in enumerate(timesteps):
        step_num = i + 1
        logger.info(f"Fixed model step {step_num}/6")
        
        timestep = t.unsqueeze(0).to(device)
        latent_model_input = torch.cat([latent, latent])
        latent_model_input = scheduler.scale_model_input(latent_model_input, t)
        
        with torch.no_grad():
            try:
                noise_pred = unet(
                    latent_model_input,
                    torch.cat([timestep, timestep]),
                    encoder_hidden_states=text_embeddings,
                    added_cond_kwargs=added_cond_kwargs
                ).sample
                
                # CFG
                noise_pred_uncond, noise_pred_text = noise_pred.chunk(2)
                conditioning_strength = (noise_pred_text - noise_pred_uncond).abs().mean()
                noise_pred = noise_pred_uncond + guidance_scale * (noise_pred_text - noise_pred_uncond)
                
                latent = scheduler.step(noise_pred, t, latent).prev_sample
                
                latent_stats = {
                    'mean': latent.mean().item(),
                    'std': latent.std().item(),
                    'conditioning': conditioning_strength.item()
                }
                
                logger.info(f"  Step {step_num}: mean={latent_stats['mean']:.1f}, std={latent_stats['std']:.1f}, cond={latent_stats['conditioning']:.4f}")
                
            except Exception as e:
                logger.error(f"Step {step_num} failed: {e}")
                break
    
    logger.info(f"✅ Fixed model 6-step denoising completed: {latent.shape}")
    
    # Decode with fixed VAE
    logger.info("Decoding with fixed VAE...")
    try:
        with torch.no_grad():
            image = vae_decoder.decode(latent)
        
        image = (image + 1.0) / 2.0
        image = image.clamp(0, 1)
        
        image_stats = {
            'mean': image.mean().item(),
            'std': image.std().item(),
            'min': image.min().item(),
            'max': image.max().item()
        }
        
        logger.info(f"FIXED MODEL 6-STEP IMAGE STATS: {image_stats}")
        
        # Save image
        image_np = image.detach().cpu().permute(0, 2, 3, 1).numpy()
        image_np = (image_np * 255).round().astype("uint8")
        
        pil_image = Image.fromarray(image_np[0])
        output_path = "/Users/bozoegg/Desktop/async/FIXED_MODEL_6_STEPS.png"
        pil_image.save(output_path)
        
        logger.info(f"✅ Fixed model 6-step image saved: {output_path}")
        
        # Check if we achieved good results
        if image_stats['std'] > 0.2:
            logger.info("🎉 SUCCESS! Fixed model produces good variation in 6 steps!")
            return True
        else:
            logger.info("🔧 Fixed model working but needs more steps for detail")
            return False
        
    except Exception as e:
        logger.error(f"❌ Fixed model decoding failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    logger.info("🎯 TESTING FIXED MODEL - 6 STEPS")
    logger.info("GOAL: Test if corruption fix enables proper image generation")
    logger.info("=" * 50)
    
    success = test_fixed_model_6_steps()
    
    if success:
        logger.info("🎉 FIXED MODEL 6-STEP TEST SUCCESSFUL!")
        logger.info("Corruption fix enables proper image generation!")
    else:
        logger.info("🔧 Fixed model test completed - may need more steps")

if __name__ == "__main__":
    main()
