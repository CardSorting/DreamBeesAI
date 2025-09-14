#!/usr/bin/env python3
"""
Compressed Model Loader - Phase 1: Standalone Components
======================================================

This module creates standalone diffusers components from compressed SDXL model tensors
without downloading any base models.
"""

import torch
import os
import logging
from typing import Dict, Any, Optional, Tuple
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class CompressedModelLoader:
    """Loader for compressed SDXL model components."""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model_data = None
        self.state_dict = None
        self.components = None
        
    def load_compressed_model(self) -> Tuple[Dict[str, torch.Tensor], Dict[str, Dict[str, torch.Tensor]]]:
        """Load the compressed model and organize components."""
        logger.info(f"Loading compressed model from: {self.model_path}")
        
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        
        # Load the compressed model
        self.model_data = torch.load(self.model_path, map_location='cpu')
        logger.info(f"✅ Loaded compressed model with keys: {list(self.model_data.keys())}")
        
        # Extract tensors
        if 'tensors' in self.model_data:
            self.state_dict = self.model_data['tensors']
            logger.info(f"✅ Found {len(self.state_dict)} tensors in compressed model")
        else:
            self.state_dict = self.model_data
            logger.info(f"✅ Using direct state dict with {len(self.state_dict)} tensors")
        
        # Organize components
        self.components = {
            'conditioner': {},
            'first_stage_model': {},
            'model': {}
        }
        
        for key, tensor in self.state_dict.items():
            if key.startswith('conditioner.'):
                self.components['conditioner'][key] = tensor
            elif key.startswith('first_stage_model.'):
                self.components['first_stage_model'][key] = tensor
            elif key.startswith('model.'):
                self.components['model'][key] = tensor
        
        logger.info(f"Compressed model components:")
        logger.info(f"  - Conditioner: {len(self.components['conditioner'])} tensors")
        logger.info(f"  - VAE: {len(self.components['first_stage_model'])} tensors")
        logger.info(f"  - UNet: {len(self.components['model'])} tensors")
        
        return self.state_dict, self.components
    
    def dequantize_tensor(self, tensor: torch.Tensor) -> torch.Tensor:
        """
        Properly dequantize uint8 tensor using the compression method from the codebase.
        Based on INT8 symmetric quantization: scale = max_abs / 127.0, zero_point = 0
        """
        if tensor.dtype == torch.uint8:
            # For symmetric quantization: dequantized = quantized * scale
            # We need to estimate the original scale since it wasn't saved
            # This is the main limitation - we're approximating the scale
            
            # Method 1: Use the quantized tensor's range to estimate scale
            quantized_max = tensor.float().max()
            quantized_min = tensor.float().min()
            
            # For symmetric quantization, the range should be [0, 255] mapped to [-max_abs, max_abs]
            # So: max_abs ≈ (quantized_max - 127) * scale_factor
            # We'll use a heuristic based on the quantized range
            
            if quantized_max > 127:
                # Estimate the original max_abs
                estimated_scale = (quantized_max - 127.0) / 127.0
            else:
                # If all values are <= 127, use a default scale
                estimated_scale = quantized_max / 127.0
            
            # Apply dequantization: (quantized - zero_point) * scale
            # Since zero_point = 0: dequantized = quantized * scale
            dequantized = (tensor.float() - 127.0) * estimated_scale
            
            return dequantized
        else:
            return tensor
    
    def create_unet_component(self):
        """Step 1: Create UNet component from compressed tensors."""
        logger.info("🔧 Step 1: Creating UNet component from compressed tensors...")
        
        if not self.components or not self.components['model']:
            raise ValueError("No UNet components found in compressed model")
        
        try:
            from diffusers import UNet2DConditionModel
            
            # We need to create the UNet architecture first
            # Since we can't download the base model, we'll need to infer the config
            # from the compressed tensor shapes
            
            unet_tensors = self.components['model']
            logger.info(f"Found {len(unet_tensors)} UNet tensors")
            
            # Analyze tensor shapes to infer UNet configuration
            config = self._infer_unet_config(unet_tensors)
            logger.info(f"Inferred UNet config: {config}")
            
            # Create UNet with inferred config
            unet = UNet2DConditionModel(**config)
            
            # Prepare state dict with dequantized tensors
            unet_state_dict = {}
            for key, tensor in unet_tensors.items():
                # Remove model prefix and fix diffusion_model naming
                new_key = key.replace('model.diffusion_model.', '')
                new_key = new_key.replace('model.', '')
                dequantized_tensor = self.dequantize_tensor(tensor)
                unet_state_dict[new_key] = dequantized_tensor.to(torch.float32)
            
            # Load the compressed weights
            missing_keys, unexpected_keys = unet.load_state_dict(unet_state_dict, strict=False)
            logger.info(f"✅ UNet created - Missing: {len(missing_keys)}, Unexpected: {len(unexpected_keys)}")
            
            if missing_keys:
                logger.warning(f"Missing keys (first 10): {missing_keys[:10]}")
            if unexpected_keys:
                logger.warning(f"Unexpected keys (first 10): {unexpected_keys[:10]}")
            
            return unet
            
        except ImportError:
            logger.error("❌ Diffusers not available. Install with: pip install diffusers")
            return None
        except Exception as e:
            logger.error(f"❌ Failed to create UNet: {e}")
            return None
    
    def _infer_unet_config(self, unet_tensors: Dict[str, torch.Tensor]) -> Dict[str, Any]:
        """Infer UNet configuration from tensor shapes."""
        # This is a simplified config inference - we'll use SDXL defaults
        # and adjust based on what we can infer from the tensors
        
        # Look for key tensors to infer dimensions
        sample_tensor_key = None
        for key in unet_tensors.keys():
            if 'input_blocks.0.0.weight' in key:
                sample_tensor_key = key
                break
        
        if sample_tensor_key:
            sample_tensor = unet_tensors[sample_tensor_key]
            in_channels = sample_tensor.shape[1] if len(sample_tensor.shape) > 1 else 4
        else:
            in_channels = 4  # SDXL default
        
        # SDXL UNet configuration
        config = {
            'sample_size': 128,  # SDXL latent size
            'in_channels': in_channels,
            'out_channels': 4,
            'center_input_sample': False,
            'flip_sin_to_cos': True,
            'freq_shift': 0,
            'down_block_types': [
                'DownBlock2D',
                'CrossAttnDownBlock2D',
                'CrossAttnDownBlock2D',
            ],
            'mid_block_type': 'UNetMidBlock2DCrossAttn',
            'up_block_types': [
                'CrossAttnUpBlock2D',
                'CrossAttnUpBlock2D',
                'UpBlock2D',
            ],
            'only_cross_attention': False,
            'block_out_channels': [320, 640, 1280],
            'layers_per_block': 2,
            'attention_head_dim': [5, 10, 20],
            'num_attention_heads': None,
            'cross_attention_dim': 2048,
            'dropout': 0.0,
            'use_linear_projection': True,
            'class_embed_type': None,
            'addition_embed_type': 'text_time',
            'addition_time_embed_dim': 256,
            'num_class_embeds': None,
            'upcast_attention': None,
            'resnet_time_scale_shift': 'default',
            'resnet_skip_time_act': False,
            'resnet_out_scale_factor': 1.0,
            'time_embedding_type': 'positional',
            'time_embedding_dim': None,
            'time_embedding_act_fn': None,
            'timestep_post_act': None,
            'time_cond_proj_dim': None,
            'conv_in_kernel': 3,
            'conv_out_kernel': 3,
            'projection_class_embeddings_input_dim': 2816,
            'attention_type': 'default',
            'class_embeddings_concat': False,
            'mid_block_only_cross_attention': None,
            'cross_attention_norm': None,
            'addition_embed_type_num_heads': 64,
        }
        
        return config
    
    def create_vae_component(self):
        """Step 2: Create VAE component from compressed tensors."""
        logger.info("🔧 Step 2: Creating VAE component from compressed tensors...")
        
        if not self.components or not self.components['first_stage_model']:
            raise ValueError("No VAE components found in compressed model")
        
        try:
            from diffusers import AutoencoderKL
            
            vae_tensors = self.components['first_stage_model']
            logger.info(f"Found {len(vae_tensors)} VAE tensors")
            
            # Infer VAE configuration from tensors
            config = self._infer_vae_config(vae_tensors)
            logger.info(f"Inferred VAE config: {config}")
            
            # Create VAE with inferred config
            vae = AutoencoderKL(**config)
            
            # Prepare state dict with dequantized tensors
            vae_state_dict = {}
            for key, tensor in vae_tensors.items():
                # Remove first_stage_model prefix
                new_key = key.replace('first_stage_model.', '')
                dequantized_tensor = self.dequantize_tensor(tensor)
                vae_state_dict[new_key] = dequantized_tensor.to(torch.float32)
            
            # Load the compressed weights
            missing_keys, unexpected_keys = vae.load_state_dict(vae_state_dict, strict=False)
            logger.info(f"✅ VAE created - Missing: {len(missing_keys)}, Unexpected: {len(unexpected_keys)}")
            
            if missing_keys:
                logger.warning(f"Missing keys (first 5): {missing_keys[:5]}")
            if unexpected_keys:
                logger.warning(f"Unexpected keys (first 5): {unexpected_keys[:5]}")
            
            return vae
            
        except ImportError:
            logger.error("❌ Diffusers not available. Install with: pip install diffusers")
            return None
        except Exception as e:
            logger.error(f"❌ Failed to create VAE: {e}")
            return None
    
    def _infer_vae_config(self, vae_tensors: Dict[str, torch.Tensor]) -> Dict[str, Any]:
        """Infer VAE configuration from tensor shapes."""
        # SDXL VAE configuration
        config = {
            'in_channels': 3,
            'out_channels': 3,
            'down_block_types': ['DownEncoderBlock2D', 'DownEncoderBlock2D', 'DownEncoderBlock2D', 'DownEncoderBlock2D'],
            'up_block_types': ['UpDecoderBlock2D', 'UpDecoderBlock2D', 'UpDecoderBlock2D', 'UpDecoderBlock2D'],
            'block_out_channels': [128, 256, 512, 512],
            'latent_channels': 4,
            'layers_per_block': 2,
            'act_fn': 'silu',
            'norm_num_groups': 32,
            'sample_size': 1024,
            'scaling_factor': 0.13025,
        }
        
        return config
    
    def create_text_encoder_components(self):
        """Step 3: Analyze Text Encoder components from compressed tensors (no base model loading)."""
        logger.info("🔧 Step 3: Analyzing Text Encoder components from compressed tensors...")
        
        if not self.components or not self.components['conditioner']:
            raise ValueError("No Text Encoder components found in compressed model")
        
        try:
            conditioner_tensors = self.components['conditioner']
            logger.info(f"Found {len(conditioner_tensors)} Text Encoder tensors")
            
            # Separate text encoder 1 and text encoder 2
            text_encoder_1_tensors = {}
            text_encoder_2_tensors = {}
            
            for key, tensor in conditioner_tensors.items():
                if 'embedders.0' in key:  # First text encoder
                    new_key = key.replace('conditioner.embedders.0.transformer.', '')
                    text_encoder_1_tensors[new_key] = tensor
                elif 'embedders.1' in key:  # Second text encoder
                    new_key = key.replace('conditioner.embedders.1.transformer.', '')
                    text_encoder_2_tensors[new_key] = tensor
            
            logger.info(f"Text Encoder 1: {len(text_encoder_1_tensors)} tensors")
            logger.info(f"Text Encoder 2: {len(text_encoder_2_tensors)} tensors")
            
            # Analyze key components
            if text_encoder_1_tensors:
                # Look for token embeddings
                token_embed_key = [k for k in text_encoder_1_tensors.keys() if 'token_embedding' in k]
                pos_embed_key = [k for k in text_encoder_1_tensors.keys() if 'position_embedding' in k]
                
                if token_embed_key:
                    token_tensor = text_encoder_1_tensors[token_embed_key[0]]
                    logger.info(f"✅ Text Encoder 1 - Token embeddings: {token_tensor.shape}")
                
                if pos_embed_key:
                    pos_tensor = text_encoder_1_tensors[pos_embed_key[0]]
                    logger.info(f"✅ Text Encoder 1 - Position embeddings: {pos_tensor.shape}")
            
            if text_encoder_2_tensors:
                # Look for token embeddings
                token_embed_key = [k for k in text_encoder_2_tensors.keys() if 'token_embedding' in k]
                pos_embed_key = [k for k in text_encoder_2_tensors.keys() if 'position_embedding' in k]
                
                if token_embed_key:
                    token_tensor = text_encoder_2_tensors[token_embed_key[0]]
                    logger.info(f"✅ Text Encoder 2 - Token embeddings: {token_tensor.shape}")
                
                if pos_embed_key:
                    pos_tensor = text_encoder_2_tensors[pos_embed_key[0]]
                    logger.info(f"✅ Text Encoder 2 - Position embeddings: {pos_tensor.shape}")
            
            # Return the organized tensors instead of models (to avoid base model loading)
            return text_encoder_1_tensors, text_encoder_2_tensors
            
        except Exception as e:
            logger.error(f"❌ Failed to analyze Text Encoders: {e}")
            return None, None

def main():
    """Test the compressed model loader."""
    model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    
    loader = CompressedModelLoader(model_path)
    
    try:
        # Load the compressed model
        logger.info("=== Loading Compressed Model ===")
        state_dict, components = loader.load_compressed_model()
        
        # Step 1: Create UNet component
        logger.info("\n=== Step 1: Creating UNet Component ===")
        unet = loader.create_unet_component()
        
        if unet is not None:
            logger.info(f"✅ UNet created successfully!")
            logger.info(f"UNet type: {type(unet)}")
            logger.info(f"UNet parameters: {sum(p.numel() for p in unet.parameters()):,}")
        else:
            logger.error("❌ Failed to create UNet")
        
        # Step 2: Create VAE component
        logger.info("\n=== Step 2: Creating VAE Component ===")
        vae = loader.create_vae_component()
        
        if vae is not None:
            logger.info(f"✅ VAE created successfully!")
            logger.info(f"VAE type: {type(vae)}")
            logger.info(f"VAE parameters: {sum(p.numel() for p in vae.parameters()):,}")
        else:
            logger.error("❌ Failed to create VAE")
        
        # Step 3: Analyze Text Encoder components
        logger.info("\n=== Step 3: Analyzing Text Encoder Components ===")
        te1_tensors, te2_tensors = loader.create_text_encoder_components()
        
        if te1_tensors is not None and te2_tensors is not None:
            logger.info(f"✅ Text Encoder components analyzed successfully!")
            logger.info(f"Text Encoder 1 tensors: {len(te1_tensors)}")
            logger.info(f"Text Encoder 2 tensors: {len(te2_tensors)}")
        else:
            logger.error("❌ Failed to analyze Text Encoder components")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")

if __name__ == "__main__":
    main()
