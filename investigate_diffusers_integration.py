#!/usr/bin/env python3
"""
Investigation: How to Hook Up Compressed Model to Diffusers
=========================================================

This script investigates the proper way to integrate the compressed SDXL model
with diffusers by understanding the expected structure and creating proper mappings.
"""

import torch
import os
import logging
import json
from typing import Dict, Any, Optional, Tuple
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def investigate_diffusers_structure():
    """Investigate how diffusers expects SDXL models to be structured."""
    logger.info("🔍 Investigating diffusers SDXL structure...")
    
    try:
        from diffusers import StableDiffusionXLPipeline
        
        # Load a minimal SDXL pipeline to understand structure
        logger.info("Loading minimal SDXL pipeline to understand structure...")
        
        # Create a pipeline from the standard model (just to inspect structure)
        model_id = "stabilityai/stable-diffusion-xl-base-1.0"
        
        # We'll load just the config without downloading weights
        try:
            from diffusers.utils import DIFFUSERS_CACHE
            from diffusers.models import UNet2DConditionModel
            from diffusers import AutoencoderKL
            from transformers import CLIPTextModel, CLIPTextModelWithProjection
            
            logger.info("Investigating component configurations...")
            
            # Get UNet config
            unet_config = UNet2DConditionModel.load_config(model_id, subfolder="unet")
            logger.info(f"✅ UNet config keys: {list(unet_config.keys())}")
            
            # Get VAE config  
            vae_config = AutoencoderKL.load_config(model_id, subfolder="vae")
            logger.info(f"✅ VAE config keys: {list(vae_config.keys())}")
            
            # Get Text Encoder configs
            te1_config = CLIPTextModel.load_config(model_id, subfolder="text_encoder")
            te2_config = CLIPTextModelWithProjection.load_config(model_id, subfolder="text_encoder_2")
            
            logger.info(f"✅ Text Encoder 1 config keys: {list(te1_config.keys())}")
            logger.info(f"✅ Text Encoder 2 config keys: {list(te2_config.keys())}")
            
            return {
                'unet': unet_config,
                'vae': vae_config,
                'text_encoder': te1_config,
                'text_encoder_2': te2_config
            }
            
        except Exception as e:
            logger.error(f"Failed to load configs: {e}")
            return None
            
    except ImportError:
        logger.error("❌ Diffusers not available")
        return None

def analyze_compressed_model_mapping():
    """Analyze how compressed model tensors map to diffusers components."""
    logger.info("🔍 Analyzing compressed model tensor mapping...")
    
    model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    
    # Load compressed model
    model_data = torch.load(model_path, map_location='cpu')
    state_dict = model_data['tensors']
    
    # Organize by component
    components = {
        'unet': {},
        'vae': {},
        'text_encoder_1': {},
        'text_encoder_2': {}
    }
    
    for key, tensor in state_dict.items():
        if key.startswith('model.diffusion_model.'):
            # UNet component
            new_key = key.replace('model.diffusion_model.', '')
            components['unet'][new_key] = tensor.shape
        elif key.startswith('first_stage_model.'):
            # VAE component
            new_key = key.replace('first_stage_model.', '')
            components['vae'][new_key] = tensor.shape
        elif key.startswith('conditioner.embedders.0.'):
            # Text Encoder 1
            new_key = key.replace('conditioner.embedders.0.transformer.', '')
            components['text_encoder_1'][new_key] = tensor.shape
        elif key.startswith('conditioner.embedders.1.'):
            # Text Encoder 2
            new_key = key.replace('conditioner.embedders.1.transformer.', '')
            components['text_encoder_2'][new_key] = tensor.shape
    
    logger.info(f"Compressed model mapping:")
    logger.info(f"  - UNet: {len(components['unet'])} tensors")
    logger.info(f"  - VAE: {len(components['vae'])} tensors")
    logger.info(f"  - Text Encoder 1: {len(components['text_encoder_1'])} tensors")
    logger.info(f"  - Text Encoder 2: {len(components['text_encoder_2'])} tensors")
    
    # Show sample mappings
    logger.info("\nSample tensor mappings:")
    for component, tensors in components.items():
        logger.info(f"\n{component.upper()}:")
        for i, (key, shape) in enumerate(list(tensors.items())[:5]):
            logger.info(f"  {key}: {shape}")
        if len(tensors) > 5:
            logger.info(f"  ... and {len(tensors) - 5} more")
    
    return components

def create_diffusers_compatible_structure():
    """Create a diffusers-compatible directory structure for the compressed model."""
    logger.info("🔧 Creating diffusers-compatible structure...")
    
    # Create output directory
    output_dir = Path("/Users/bozoegg/Desktop/async/compressed_diffusers_model")
    output_dir.mkdir(exist_ok=True)
    
    # Load compressed model
    model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    model_data = torch.load(model_path, map_location='cpu')
    state_dict = model_data['tensors']
    
    def dequantize_tensor(tensor):
        """Dequantize uint8 tensor."""
        if tensor.dtype == torch.uint8:
            float_tensor = tensor.float()
            centered = float_tensor - 127.5
            scale_factor = max(abs(centered.max()), abs(centered.min())) / 127.5
            if scale_factor == 0:
                scale_factor = 1.0 / 127.5
            return centered * scale_factor
        return tensor
    
    # Create UNet component
    logger.info("Creating UNet component...")
    unet_dir = output_dir / "unet"
    unet_dir.mkdir(exist_ok=True)
    
    unet_tensors = {}
    for key, tensor in state_dict.items():
        if key.startswith('model.diffusion_model.'):
            new_key = key.replace('model.diffusion_model.', '')
            dequantized = dequantize_tensor(tensor)
            unet_tensors[new_key] = dequantized.to(torch.float16)
    
    # Save UNet weights
    torch.save(unet_tensors, unet_dir / "diffusion_pytorch_model.bin")
    
    # Create UNet config
    unet_config = {
        "_class_name": "UNet2DConditionModel",
        "_diffusers_version": "0.21.0",
        "_name_or_path": "stabilityai/stable-diffusion-xl-base-1.0",
        "sample_size": 128,
        "in_channels": 4,
        "out_channels": 4,
        "center_input_sample": False,
        "flip_sin_to_cos": True,
        "freq_shift": 0,
        "down_block_types": [
            "DownBlock2D",
            "CrossAttnDownBlock2D",
            "CrossAttnDownBlock2D"
        ],
        "mid_block_type": "UNetMidBlock2DCrossAttn",
        "up_block_types": [
            "CrossAttnUpBlock2D",
            "CrossAttnUpBlock2D",
            "UpBlock2D"
        ],
        "only_cross_attention": False,
        "block_out_channels": [320, 640, 1280],
        "layers_per_block": 2,
        "attention_head_dim": [5, 10, 20],
        "num_attention_heads": None,
        "cross_attention_dim": 2048,
        "dropout": 0.0,
        "use_linear_projection": True,
        "class_embed_type": None,
        "addition_embed_type": "text_time",
        "addition_time_embed_dim": 256,
        "num_class_embeds": None,
        "upcast_attention": None,
        "resnet_time_scale_shift": "default",
        "resnet_skip_time_act": False,
        "resnet_out_scale_factor": 1.0,
        "time_embedding_type": "positional",
        "time_embedding_dim": None,
        "time_embedding_act_fn": None,
        "timestep_post_act": None,
        "time_cond_proj_dim": None,
        "conv_in_kernel": 3,
        "conv_out_kernel": 3,
        "projection_class_embeddings_input_dim": 2816,
        "attention_type": "default",
        "class_embeddings_concat": False,
        "mid_block_only_cross_attention": None,
        "cross_attention_norm": None,
        "addition_embed_type_num_heads": 64
    }
    
    with open(unet_dir / "config.json", "w") as f:
        json.dump(unet_config, f, indent=2)
    
    logger.info(f"✅ UNet component created: {len(unet_tensors)} tensors")
    
    # Create VAE component
    logger.info("Creating VAE component...")
    vae_dir = output_dir / "vae"
    vae_dir.mkdir(exist_ok=True)
    
    vae_tensors = {}
    for key, tensor in state_dict.items():
        if key.startswith('first_stage_model.'):
            new_key = key.replace('first_stage_model.', '')
            dequantized = dequantize_tensor(tensor)
            vae_tensors[new_key] = dequantized.to(torch.float16)
    
    # Save VAE weights
    torch.save(vae_tensors, vae_dir / "diffusion_pytorch_model.bin")
    
    # Create VAE config
    vae_config = {
        "_class_name": "AutoencoderKL",
        "_diffusers_version": "0.21.0",
        "_name_or_path": "stabilityai/stable-diffusion-xl-base-1.0",
        "in_channels": 3,
        "out_channels": 3,
        "down_block_types": [
            "DownEncoderBlock2D",
            "DownEncoderBlock2D",
            "DownEncoderBlock2D",
            "DownEncoderBlock2D"
        ],
        "up_block_types": [
            "UpDecoderBlock2D",
            "UpDecoderBlock2D",
            "UpDecoderBlock2D",
            "UpDecoderBlock2D"
        ],
        "block_out_channels": [128, 256, 512, 512],
        "latent_channels": 4,
        "layers_per_block": 2,
        "act_fn": "silu",
        "norm_num_groups": 32,
        "sample_size": 1024,
        "scaling_factor": 0.13025
    }
    
    with open(vae_dir / "config.json", "w") as f:
        json.dump(vae_config, f, indent=2)
    
    logger.info(f"✅ VAE component created: {len(vae_tensors)} tensors")
    
    # Create model_index.json
    logger.info("Creating model_index.json...")
    model_index = {
        "_class_name": "StableDiffusionXLPipeline",
        "_diffusers_version": "0.21.0",
        "unet": ["diffusers", "UNet2DConditionModel"],
        "vae": ["diffusers", "AutoencoderKL"],
        "text_encoder": ["transformers", "CLIPTextModel"],
        "text_encoder_2": ["transformers", "CLIPTextModelWithProjection"],
        "tokenizer": ["transformers", "CLIPTokenizer"],
        "tokenizer_2": ["transformers", "CLIPTokenizer"],
        "scheduler": ["diffusers", "EulerDiscreteScheduler"],
        "requires_safety_checker": False
    }
    
    with open(output_dir / "model_index.json", "w") as f:
        json.dump(model_index, f, indent=2)
    
    logger.info(f"✅ Diffusers-compatible structure created at: {output_dir}")
    return output_dir

def test_diffusers_loading():
    """Test loading the compressed model using diffusers structure."""
    logger.info("🧪 Testing diffusers loading...")
    
    try:
        from diffusers import StableDiffusionXLPipeline
        
        # Create the diffusers-compatible structure
        model_dir = create_diffusers_compatible_structure()
        
        # Try to load with diffusers
        logger.info(f"Attempting to load from: {model_dir}")
        
        try:
            # Load just the UNet first to test
            from diffusers import UNet2DConditionModel
            unet = UNet2DConditionModel.from_pretrained(str(model_dir), subfolder="unet")
            logger.info(f"✅ UNet loaded successfully: {type(unet)}")
            
            # Load just the VAE
            from diffusers import AutoencoderKL
            vae = AutoencoderKL.from_pretrained(str(model_dir), subfolder="vae")
            logger.info(f"✅ VAE loaded successfully: {type(vae)}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Component loading failed: {e}")
            return False
            
    except ImportError:
        logger.error("❌ Diffusers not available")
        return False

def main():
    """Main investigation function."""
    logger.info("🔍 Investigating Diffusers Integration for Compressed SDXL Model")
    
    try:
        # Step 1: Investigate diffusers structure
        logger.info("\n=== Step 1: Investigating Diffusers Structure ===")
        configs = investigate_diffusers_structure()
        
        # Step 2: Analyze compressed model mapping
        logger.info("\n=== Step 2: Analyzing Compressed Model Mapping ===")
        mapping = analyze_compressed_model_mapping()
        
        # Step 3: Create diffusers-compatible structure
        logger.info("\n=== Step 3: Creating Diffusers-Compatible Structure ===")
        diffusers_structure = create_diffusers_compatible_structure()
        
        # Step 4: Test diffusers loading
        logger.info("\n=== Step 4: Testing Diffusers Loading ===")
        loading_success = test_diffusers_loading()
        
        # Summary
        logger.info("\n=== Investigation Summary ===")
        logger.info(f"Diffusers structure investigation: {'✅ SUCCESS' if configs else '❌ FAILED'}")
        logger.info(f"Compressed model mapping: {'✅ SUCCESS' if mapping else '❌ FAILED'}")
        logger.info(f"Diffusers-compatible structure: {'✅ SUCCESS' if diffusers_structure else '❌ FAILED'}")
        logger.info(f"Diffusers loading test: {'✅ SUCCESS' if loading_success else '❌ FAILED'}")
        
        if configs and mapping and diffusers_structure and loading_success:
            logger.info("🎉 Investigation Complete! Ready to create proper diffusers integration!")
            logger.info(f"📁 Diffusers-compatible model saved at: {diffusers_structure}")
        else:
            logger.warning("⚠️ Some investigation steps failed. Check the logs above for details.")
        
    except Exception as e:
        logger.error(f"❌ Investigation failed: {e}")

if __name__ == "__main__":
    main()
