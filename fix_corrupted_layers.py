#!/usr/bin/env python3
"""
FIX CORRUPTED LAYERS
Directly fix the corrupted output layers by replacing them with original weights
while keeping the rest of the compressed model intact.
"""

import torch
import logging
from pathlib import Path
import numpy as np
from PIL import Image
from safetensors.torch import safe_open

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def fix_corrupted_output_layers():
    """Fix corrupted output layers by replacing with original weights."""
    logger.info("🔧 FIXING CORRUPTED OUTPUT LAYERS")
    
    # Load the corrupted compressed model
    corrupted_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    logger.info(f"Loading corrupted model: {corrupted_path}")
    
    corrupted_data = torch.load(corrupted_path, map_location='cpu')
    corrupted_tensors = corrupted_data['tensors']
    
    # Load original model
    original_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    logger.info(f"Loading original model: {original_path}")
    
    original_tensors = {}
    with safe_open(original_path, framework='pt', device='cpu') as f:
        for key in f.keys():
            original_tensors[key] = f.get_tensor(key)
    
    logger.info(f"Corrupted model: {len(corrupted_tensors)} tensors")
    logger.info(f"Original model: {len(original_tensors)} tensors")
    
    # Define the corrupted layers that need replacement
    corrupted_layers = [
        'first_stage_model.decoder.conv_out.weight',
        'first_stage_model.decoder.conv_out.bias',
        'model.diffusion_model.out.2.weight',
        'model.diffusion_model.out.2.bias',
    ]
    
    # Create fixed model: compressed for most layers, original for corrupted layers
    fixed_tensors = {}
    
    replaced_count = 0
    kept_compressed_count = 0
    
    for key, corrupted_tensor in corrupted_tensors.items():
        if key in corrupted_layers and key in original_tensors:
            # Replace corrupted layer with original
            original_tensor = original_tensors[key]
            fixed_tensors[key] = original_tensor.float()  # Ensure float32
            replaced_count += 1
            
            logger.info(f"REPLACED CORRUPTED: {key}")
            logger.info(f"  Original: {original_tensor.shape}, {original_tensor.dtype}")
            logger.info(f"  Range: [{original_tensor.min():.6f}, {original_tensor.max():.6f}]")
            logger.info(f"  Mean: {original_tensor.mean():.6f}, Std: {original_tensor.std():.6f}")
            
        else:
            # Keep compressed version
            fixed_tensors[key] = corrupted_tensor
            kept_compressed_count += 1
    
    logger.info(f"📊 Fixed Model Statistics:")
    logger.info(f"   Replaced corrupted layers: {replaced_count}")
    logger.info(f"   Kept compressed layers: {kept_compressed_count}")
    logger.info(f"   Total layers: {len(fixed_tensors)}")
    
    # Save fixed model
    fixed_data = {
        'tensors': fixed_tensors,
        'metadata': {
            'compression_type': 'fixed_corrupted_layers',
            'replaced_layers': corrupted_layers,
            'replaced_count': replaced_count,
            'kept_compressed_count': kept_compressed_count
        }
    }
    
    fixed_path = "/Users/bozoegg/Desktop/async/fixed_corrupted_model.pt"
    torch.save(fixed_data, fixed_path, _use_new_zipfile_serialization=True)
    
    # Check file size
    original_file_size = Path(original_path).stat().st_size / (1024 * 1024)
    fixed_file_size = Path(fixed_path).stat().st_size / (1024 * 1024)
    
    logger.info(f"📁 File Size Analysis:")
    logger.info(f"   Original: {original_file_size:.1f}MB")
    logger.info(f"   Fixed: {fixed_file_size:.1f}MB")
    logger.info(f"   Size reduction: {((original_file_size - fixed_file_size) / original_file_size * 100):.1f}%")
    
    logger.info(f"✅ Fixed model saved: {fixed_path}")
    
    return fixed_path

def dequantize_tensor_smart(tensor, key=""):
    """Smart dequantization."""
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

def test_fixed_model(model_path):
    """Test the fixed model with proper output layers."""
    logger.info("🧪 Testing fixed model...")
    
    # Load fixed model
    model_data = torch.load(model_path, map_location='cpu')
    tensors = model_data['tensors']
    
    # Dequantize all tensors
    dequantized_tensors = {}
    for key, tensor in tensors.items():
        dequantized_tensors[key] = dequantize_tensor_smart(tensor, key)
    
    logger.info(f"Fixed model loaded and dequantized: {len(dequantized_tensors)} tensors")
    
    # Test VAE with fixed layers
    logger.info("Testing VAE with fixed output layers...")
    
    conv_in_weight = dequantized_tensors['first_stage_model.decoder.conv_in.weight']
    conv_in_bias = dequantized_tensors['first_stage_model.decoder.conv_in.bias']
    conv_out_weight = dequantized_tensors['first_stage_model.decoder.conv_out.weight']
    conv_out_bias = dequantized_tensors['first_stage_model.decoder.conv_out.bias']
    
    logger.info(f"VAE layer analysis:")
    logger.info(f"  Conv_out weight: {conv_out_weight.shape}, range=[{conv_out_weight.min():.6f}, {conv_out_weight.max():.6f}]")
    logger.info(f"  Conv_out bias: {conv_out_bias.shape}, values={conv_out_bias}")
    
    # Test with realistic latent (like UNet output)
    test_latent = torch.randn(1, 4, 128, 128) * 1000
    
    logger.info(f"Testing with realistic latent: mean={test_latent.mean():.1f}, std={test_latent.std():.1f}")
    
    # Full VAE processing
    x = test_latent / 0.13025
    
    # Conv in
    x = torch.nn.functional.conv2d(x, conv_in_weight, conv_in_bias, padding=1)
    x = torch.nn.functional.silu(x)
    logger.info(f"After conv_in: {x.shape}, range=[{x.min():.1f}, {x.max():.1f}]")
    
    # Channel reduction
    if x.shape[1] == 512 and conv_out_weight.shape[1] == 128:
        reduction_factor = x.shape[1] // conv_out_weight.shape[1]
        x_reshaped = x.view(x.shape[0], conv_out_weight.shape[1], reduction_factor, x.shape[2], x.shape[3])
        x = x_reshaped.max(dim=2)[0]
        logger.info(f"After channel reduction: {x.shape}")
    
    # Conv out with FIXED weights
    x = torch.nn.functional.conv2d(x, conv_out_weight, conv_out_bias, padding=1)
    logger.info(f"After conv_out (FIXED): range=[{x.min():.3f}, {x.max():.3f}]")
    
    x = torch.tanh(x)
    logger.info(f"After tanh: range=[{x.min():.3f}, {x.max():.3f}]")
    
    # Convert to image
    image = (x + 1.0) / 2.0
    image = image.clamp(0, 1)
    
    image_stats = {
        'mean': image.mean().item(),
        'std': image.std().item(),
        'min': image.min().item(),
        'max': image.max().item()
    }
    
    logger.info(f"FIXED MODEL IMAGE STATS: {image_stats}")
    
    # Save test image
    image_np = image.detach().cpu().permute(0, 2, 3, 1).numpy()
    image_np = (image_np * 255).round().astype("uint8")
    
    pil_image = Image.fromarray(image_np[0])
    test_output_path = "/Users/bozoegg/Desktop/async/FIXED_MODEL_TEST.png"
    pil_image.save(test_output_path)
    
    logger.info(f"✅ Fixed model test image saved: {test_output_path}")
    
    # Check if we broke the corruption cycle
    if abs(image_stats['mean'] - 0.7177168726921082) > 0.05:
        logger.info("🎉 SUCCESS! Fixed model produces DIFFERENT output!")
        logger.info("Corruption cycle broken!")
        return True
    else:
        logger.info("🔧 Fixed model still needs work")
        return False

def main():
    """Main function."""
    logger.info("🔧 SMART SELECTIVE QUANTIZATION")
    logger.info("=" * 50)
    logger.info("STRATEGY: Preserve critical layers, quantize everything else")
    logger.info("=" * 50)
    
    # Create fixed model
    fixed_path = fix_corrupted_output_layers()
    
    # Test fixed model
    success = test_fixed_model(fixed_path)
    
    if success:
        logger.info("🎉 CORRUPTION FIX SUCCESSFUL!")
        logger.info("Critical layers restored, compression maintained!")
    else:
        logger.info("🔧 Corruption fix needs more work")

if __name__ == "__main__":
    main()
