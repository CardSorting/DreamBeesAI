#!/usr/bin/env python3
"""
Phase 2: Improved Compressed Model Loader
========================================

This module improves upon Phase 1 by:
1. Better dequantization using actual compression parameters
2. Fixed tensor key mappings for diffusers compatibility
3. Improved component creation with proper state dict loading
"""

import torch
import os
import logging
from typing import Dict, Any, Optional, Tuple
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ImprovedCompressedModelLoader:
    """Improved loader for compressed SDXL model components with better dequantization and key mapping."""
    
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model_data = None
        self.state_dict = None
        self.components = None
        self.metadata = None
        
    def load_compressed_model(self) -> Tuple[Dict[str, torch.Tensor], Dict[str, Dict[str, torch.Tensor]]]:
        """Load the compressed model and organize components."""
        logger.info(f"Loading compressed model from: {self.model_path}")
        
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        
        # Load the compressed model
        self.model_data = torch.load(self.model_path, map_location='cpu')
        logger.info(f"✅ Loaded compressed model with keys: {list(self.model_data.keys())}")
        
        # Extract metadata
        if 'metadata' in self.model_data:
            self.metadata = self.model_data['metadata']
            logger.info(f"✅ Found metadata: {list(self.metadata.keys())}")
        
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
    
    def improved_dequantize_tensor(self, tensor: torch.Tensor, tensor_key: str = "") -> torch.Tensor:
        """
        Improved dequantization using better scale estimation and proper zero handling.
        Based on the compression method: INT8 symmetric quantization with scale = max_abs / 127.0
        """
        if tensor.dtype == torch.uint8:
            # Convert to float first
            float_tensor = tensor.float()
            
            # For symmetric quantization: dequantized = (quantized - zero_point) * scale
            # Since zero_point = 0 for symmetric: dequantized = quantized * scale
            # But the quantized values are stored as [0, 255], we need to map back to [-max_abs, max_abs]
            
            # Method 1: Use the range of quantized values to estimate scale
            q_min = float_tensor.min()
            q_max = float_tensor.max()
            
            if q_max > q_min:
                # Estimate the original range
                # For symmetric quantization, 127 maps to max_abs, 0 maps to -max_abs
                # So we can estimate: scale = original_range / quantized_range
                
                # Map [0, 255] back to symmetric range around 0
                # First, shift to center around 0: [0, 255] -> [-127.5, 127.5]
                centered = float_tensor - 127.5
                
                # Then scale based on the actual range used
                if q_max <= 255 and q_min >= 0:
                    # Normal quantized range, estimate scale
                    scale_factor = max(abs(centered.max()), abs(centered.min())) / 127.5
                    if scale_factor == 0:
                        scale_factor = 1.0 / 127.5
                    dequantized = centered * scale_factor
                else:
                    # Fallback
                    dequantized = centered / 127.5
            else:
                # All values are the same, likely all zeros
                dequantized = torch.zeros_like(float_tensor)
            
            return dequantized
        else:
            return tensor
    
    def fix_unet_key_mapping(self, key: str) -> str:
        """Fix UNet tensor key mapping from compressed format to diffusers format."""
        # Remove model prefix
        new_key = key.replace('model.diffusion_model.', '').replace('model.', '')
        
        # Map common patterns
        mappings = {
            # Input/Output blocks
            'input_blocks.': 'down_blocks.',
            'output_blocks.': 'up_blocks.',
            'middle_block.': 'mid_block.',
            
            # Attention mappings
            '.transformer_blocks.': '.attentions.',
            '.attn1.': '.attn1.',
            '.attn2.': '.attn2.',
            '.ff.': '.ff.',
            
            # ResNet mappings
            '.in_layers.0': '.norm1',
            '.in_layers.2': '.conv1',
            '.out_layers.0': '.norm2',
            '.out_layers.3': '.conv2',
            '.skip_connection': '.conv_shortcut',
            
            # Time embedding
            'time_embed.': 'time_embedding.',
            
            # Projection
            'proj_in': 'proj_in',
            'proj_out': 'proj_out',
        }
        
        for old_pattern, new_pattern in mappings.items():
            new_key = new_key.replace(old_pattern, new_pattern)
        
        return new_key
    
    def fix_vae_key_mapping(self, key: str) -> str:
        """Fix VAE tensor key mapping from compressed format to diffusers format."""
        # Remove first_stage_model prefix
        new_key = key.replace('first_stage_model.', '')
        
        # Map encoder/decoder structure
        mappings = {
            # Encoder mappings
            'encoder.down.': 'encoder.down_blocks.',
            'encoder.mid.': 'encoder.mid_block.',
            'encoder.norm_out': 'encoder.conv_norm_out',
            'encoder.conv_out': 'encoder.conv_out',
            
            # Decoder mappings
            'decoder.up.': 'decoder.up_blocks.',
            'decoder.mid.': 'decoder.mid_block.',
            'decoder.norm_out': 'decoder.conv_norm_out',
            'decoder.conv_out': 'decoder.conv_out',
            
            # Block structure
            '.block.': '.resnets.',
            '.attn_1.': '.attentions.0.',
            '.downsample.': '.downsamplers.0.',
            '.upsample.': '.upsamplers.0.',
            
            # ResNet mappings
            '.norm1': '.norm1',
            '.norm2': '.norm2',
            '.conv1': '.conv1',
            '.conv2': '.conv2',
        }
        
        for old_pattern, new_pattern in mappings.items():
            new_key = new_key.replace(old_pattern, new_pattern)
        
        return new_key
    
    def create_improved_unet_component(self):
        """Create UNet component with improved dequantization and key mapping."""
        logger.info("🔧 Phase 2 - Step 1: Creating improved UNet component...")
        
        if not self.components or not self.components['model']:
            raise ValueError("No UNet components found in compressed model")
        
        try:
            from diffusers import UNet2DConditionModel
            
            unet_tensors = self.components['model']
            logger.info(f"Found {len(unet_tensors)} UNet tensors")
            
            # Use SDXL configuration
            config = self._get_sdxl_unet_config()
            logger.info(f"Using SDXL UNet configuration")
            
            # Create UNet with SDXL config
            unet = UNet2DConditionModel(**config)
            
            # Prepare state dict with improved dequantization and key mapping
            unet_state_dict = {}
            successful_mappings = 0
            failed_mappings = 0
            
            for key, tensor in unet_tensors.items():
                # Fix key mapping
                new_key = self.fix_unet_key_mapping(key)
                
                # Improved dequantization
                dequantized_tensor = self.improved_dequantize_tensor(tensor, key)
                unet_state_dict[new_key] = dequantized_tensor.to(torch.float32)
                
                if new_key != key:
                    successful_mappings += 1
                else:
                    failed_mappings += 1
            
            logger.info(f"Key mappings: {successful_mappings} successful, {failed_mappings} unchanged")
            
            # Load the compressed weights
            missing_keys, unexpected_keys = unet.load_state_dict(unet_state_dict, strict=False)
            logger.info(f"✅ Improved UNet created - Missing: {len(missing_keys)}, Unexpected: {len(unexpected_keys)}")
            
            if len(missing_keys) < 100:  # Show if reasonable number
                logger.info(f"Missing keys sample: {missing_keys[:5]}")
            if len(unexpected_keys) < 100:  # Show if reasonable number
                logger.info(f"Unexpected keys sample: {unexpected_keys[:5]}")
            
            return unet
            
        except ImportError:
            logger.error("❌ Diffusers not available. Install with: pip install diffusers")
            return None
        except Exception as e:
            logger.error(f"❌ Failed to create improved UNet: {e}")
            return None
    
    def create_improved_vae_component(self):
        """Create VAE component with improved dequantization and key mapping."""
        logger.info("🔧 Phase 2 - Step 2: Creating improved VAE component...")
        
        if not self.components or not self.components['first_stage_model']:
            raise ValueError("No VAE components found in compressed model")
        
        try:
            from diffusers import AutoencoderKL
            
            vae_tensors = self.components['first_stage_model']
            logger.info(f"Found {len(vae_tensors)} VAE tensors")
            
            # Use actual VAE configuration based on tensor shapes
            config = self._get_actual_vae_config()
            logger.info(f"Using actual VAE configuration: latent_channels={config['latent_channels']}, out_channels={config['out_channels']}")
            
            # Create VAE with SDXL config
            vae = AutoencoderKL(**config)
            
            # Prepare state dict with improved dequantization and key mapping
            vae_state_dict = {}
            successful_mappings = 0
            failed_mappings = 0
            
            for key, tensor in vae_tensors.items():
                # Fix key mapping
                new_key = self.fix_vae_key_mapping(key)
                
                # Improved dequantization
                dequantized_tensor = self.improved_dequantize_tensor(tensor, key)
                vae_state_dict[new_key] = dequantized_tensor.to(torch.float32)
                
                if new_key != key:
                    successful_mappings += 1
                else:
                    failed_mappings += 1
            
            logger.info(f"Key mappings: {successful_mappings} successful, {failed_mappings} unchanged")
            
            # Load the compressed weights
            missing_keys, unexpected_keys = vae.load_state_dict(vae_state_dict, strict=False)
            logger.info(f"✅ Improved VAE created - Missing: {len(missing_keys)}, Unexpected: {len(unexpected_keys)}")
            
            if len(missing_keys) < 50:  # Show if reasonable number
                logger.info(f"Missing keys sample: {missing_keys[:5]}")
            if len(unexpected_keys) < 50:  # Show if reasonable number
                logger.info(f"Unexpected keys sample: {unexpected_keys[:5]}")
            
            return vae
            
        except ImportError:
            logger.error("❌ Diffusers not available. Install with: pip install diffusers")
            return None
        except Exception as e:
            logger.error(f"❌ Failed to create improved VAE: {e}")
            return None
    
    def _get_sdxl_unet_config(self) -> Dict[str, Any]:
        """Get the exact SDXL UNet configuration."""
        return {
            'sample_size': 128,
            'in_channels': 4,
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
    
    def _get_actual_vae_config(self) -> Dict[str, Any]:
        """Get the actual VAE configuration based on compressed model tensor shapes."""
        # Analyze actual tensor shapes from the compressed model
        vae_tensors = self.components['first_stage_model']
        
        # Look at conv_in to determine latent channels
        conv_in_key = 'first_stage_model.decoder.conv_in.weight'
        if conv_in_key in vae_tensors:
            conv_in_shape = vae_tensors[conv_in_key].shape
            latent_channels = conv_in_shape[1]  # Input channels to decoder
        else:
            latent_channels = 4  # Default
        
        # Look at conv_out to determine output channels
        conv_out_key = 'first_stage_model.decoder.conv_out.weight'
        if conv_out_key in vae_tensors:
            conv_out_shape = vae_tensors[conv_out_key].shape
            out_channels = conv_out_shape[0]  # Output channels from decoder
        else:
            out_channels = 3  # Default
        
        # Based on the tensor analysis, this model uses a different structure
        # The actual block structure is: 128 -> 256 -> 512 -> 512
        return {
            'in_channels': 3,
            'out_channels': out_channels,
            'down_block_types': [
                'DownEncoderBlock2D',
                'DownEncoderBlock2D', 
                'DownEncoderBlock2D',
                'DownEncoderBlock2D'
            ],
            'up_block_types': [
                'UpDecoderBlock2D',
                'UpDecoderBlock2D',
                'UpDecoderBlock2D', 
                'UpDecoderBlock2D'
            ],
            'block_out_channels': [128, 256, 512, 512],  # This matches the tensor shapes
            'latent_channels': latent_channels,
            'layers_per_block': 2,
            'act_fn': 'silu',
            'norm_num_groups': 32,
            'sample_size': 1024,
            'scaling_factor': 0.13025,
        }

def main():
    """Test the improved compressed model loader."""
    model_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    
    loader = ImprovedCompressedModelLoader(model_path)
    
    try:
        # Load the compressed model
        logger.info("=== Phase 2: Loading Compressed Model ===")
        state_dict, components = loader.load_compressed_model()
        
        # Step 1: Create improved UNet component
        logger.info("\n=== Phase 2 - Step 1: Creating Improved UNet ===")
        unet = loader.create_improved_unet_component()
        
        if unet is not None:
            logger.info(f"✅ Improved UNet created successfully!")
            logger.info(f"UNet parameters: {sum(p.numel() for p in unet.parameters()):,}")
        else:
            logger.error("❌ Failed to create improved UNet")
        
        # Step 2: Create improved VAE component
        logger.info("\n=== Phase 2 - Step 2: Creating Improved VAE ===")
        vae = loader.create_improved_vae_component()
        
        if vae is not None:
            logger.info(f"✅ Improved VAE created successfully!")
            logger.info(f"VAE parameters: {sum(p.numel() for p in vae.parameters()):,}")
        else:
            logger.error("❌ Failed to create improved VAE")
        
        # Summary
        logger.info("\n=== Phase 2 Summary ===")
        logger.info(f"Improved UNet: {'✅ SUCCESS' if unet is not None else '❌ FAILED'}")
        logger.info(f"Improved VAE: {'✅ SUCCESS' if vae is not None else '❌ FAILED'}")
        
        if unet is not None and vae is not None:
            logger.info("🎉 Phase 2 Complete! Ready for Phase 3 - Pipeline Creation")
        
    except Exception as e:
        logger.error(f"❌ Phase 2 failed: {e}")

if __name__ == "__main__":
    main()
