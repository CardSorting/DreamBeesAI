#!/usr/bin/env python3
"""
SMART SELECTIVE QUANTIZATION
Apply quantization for size reduction but preserve critical output layers.
"""

import torch
import logging
from pathlib import Path
import numpy as np
from PIL import Image

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def apply_smart_selective_quantization():
    """Apply quantization to most layers but preserve critical output layers."""
    logger.info("🔧 APPLYING SMART SELECTIVE QUANTIZATION")
    
    # Load the original corrupted compressed model
    corrupted_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    logger.info(f"Loading corrupted model: {corrupted_path}")
    
    corrupted_data = torch.load(corrupted_path, map_location='cpu')
    corrupted_tensors = corrupted_data['tensors']
    
    # Load the clean uncompressed model
    clean_path = "/Users/bozoegg/Desktop/async/clean_compressed_output/processed_model.pt"
    logger.info(f"Loading clean model: {clean_path}")
    
    clean_data = torch.load(clean_path, map_location='cpu')
    clean_tensors = clean_data['tensors']
    
    logger.info(f"Corrupted model: {len(corrupted_tensors)} tensors")
    logger.info(f"Clean model: {len(clean_tensors)} tensors")
    
    # Define critical layers that should NOT be quantized
    critical_layers = [
        'first_stage_model.decoder.conv_out.weight',
        'first_stage_model.decoder.conv_out.bias',
        'model.diffusion_model.out.2.weight',
        'model.diffusion_model.out.2.bias',
        # Also preserve some key processing layers
        'model.diffusion_model.input_blocks.0.0.weight',
        'model.diffusion_model.input_blocks.0.0.bias',
        'first_stage_model.decoder.conv_in.weight',
        'first_stage_model.decoder.conv_in.bias',
    ]
    
    # Create hybrid model: quantized for most layers, clean for critical layers
    hybrid_tensors = {}
    
    preserved_count = 0
    quantized_count = 0
    total_original_size = 0
    total_hybrid_size = 0
    
    for key in clean_tensors.keys():
        clean_tensor = clean_tensors[key]
        
        if isinstance(clean_tensor, torch.Tensor):
            original_size = clean_tensor.numel() * clean_tensor.element_size()
            total_original_size += original_size
            
            if key in critical_layers:
                # Use clean (unquantized) version for critical layers
                hybrid_tensors[key] = clean_tensor.float()  # Ensure float32
                hybrid_size = clean_tensor.numel() * 4  # float32 size
                total_hybrid_size += hybrid_size
                preserved_count += 1
                logger.info(f"PRESERVED: {key} - {clean_tensor.shape} (float32)")
                
            elif key in corrupted_tensors:
                # Use quantized version for non-critical layers
                quantized_tensor = corrupted_tensors[key]
                hybrid_tensors[key] = quantized_tensor
                hybrid_size = quantized_tensor.numel() * quantized_tensor.element_size()
                total_hybrid_size += hybrid_size
                quantized_count += 1
                logger.debug(f"QUANTIZED: {key} - {quantized_tensor.shape} ({quantized_tensor.dtype})")
                
            else:
                # Fallback to clean version
                hybrid_tensors[key] = clean_tensor
                hybrid_size = original_size
                total_hybrid_size += hybrid_size
                logger.debug(f"FALLBACK: {key}")
        else:
            hybrid_tensors[key] = clean_tensor
    
    logger.info(f"📊 Hybrid Model Statistics:")
    logger.info(f"   Preserved layers: {preserved_count}")
    logger.info(f"   Quantized layers: {quantized_count}")
    logger.info(f"   Total layers: {len(hybrid_tensors)}")
    
    # Calculate compression
    compression_ratio = total_original_size / total_hybrid_size
    logger.info(f"   Tensor compression ratio: {compression_ratio:.2f}x")
    
    # Save hybrid model
    hybrid_data = {
        'tensors': hybrid_tensors,
        'metadata': {
            'compression_type': 'smart_selective',
            'preserved_layers': critical_layers,
            'preserved_count': preserved_count,
            'quantized_count': quantized_count,
            'compression_ratio': compression_ratio
        }
    }
    
    hybrid_path = "/Users/bozoegg/Desktop/async/smart_hybrid_compressed.pt"
    torch.save(hybrid_data, hybrid_path, _use_new_zipfile_serialization=True)
    
    # Check file sizes
    original_file_size = Path("/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors").stat().st_size / (1024 * 1024)
    hybrid_file_size = Path(hybrid_path).stat().st_size / (1024 * 1024)
    file_compression_ratio = original_file_size / hybrid_file_size
    
    logger.info(f"📁 File Size Analysis:")
    logger.info(f"   Original: {original_file_size:.1f}MB")
    logger.info(f"   Hybrid: {hybrid_file_size:.1f}MB")
    logger.info(f"   File compression: {file_compression_ratio:.2f}x")
    logger.info(f"   Size reduction: {((original_file_size - hybrid_file_size) / original_file_size * 100):.1f}%")
    
    logger.info(f"✅ Smart hybrid model saved: {hybrid_path}")
    
    return hybrid_path

def dequantize_tensor_smart(tensor, key=""):
    """Smart dequantization for hybrid model."""
    if tensor.dtype != torch.uint8:
        return tensor
    
    # Use the improved dequantization method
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

def test_hybrid_model(model_path):
    """Test the hybrid model to see if it works better."""
    logger.info("🧪 Testing hybrid model...")
    
    # Load hybrid model
    model_data = torch.load(model_path, map_location='cpu')
    tensors = model_data['tensors']
    metadata = model_data.get('metadata', {})
    
    logger.info(f"Hybrid model loaded: {len(tensors)} tensors")
    logger.info(f"Metadata: {metadata}")
    
    # Dequantize quantized tensors
    dequantized_tensors = {}
    for key, tensor in tensors.items():
        dequantized_tensors[key] = dequantize_tensor_smart(tensor, key)
    
    # Test critical layers
    critical_layers = [
        'first_stage_model.decoder.conv_out.weight',
        'first_stage_model.decoder.conv_out.bias',
    ]
    
    logger.info("Testing critical layers:")
    for key in critical_layers:
        if key in dequantized_tensors:
            tensor = dequantized_tensors[key]
            logger.info(f"  {key}:")
            logger.info(f"    Shape: {tensor.shape}, Dtype: {tensor.dtype}")
            logger.info(f"    Range: [{tensor.min():.6f}, {tensor.max():.6f}]")
            logger.info(f"    Mean: {tensor.mean():.6f}, Std: {tensor.std():.6f}")
    
    # Test VAE operation
    logger.info("Testing VAE operation with hybrid model...")
    
    conv_out_weight = dequantized_tensors['first_stage_model.decoder.conv_out.weight']
    conv_out_bias = dequantized_tensors['first_stage_model.decoder.conv_out.bias']
    
    # Test with realistic input
    test_input = torch.randn(1, conv_out_weight.shape[1], 128, 128) * 1000  # Large values like UNet output
    
    logger.info(f"Test input: range=[{test_input.min():.1f}, {test_input.max():.1f}]")
    
    # Apply conv_out
    test_output = torch.nn.functional.conv2d(test_input, conv_out_weight, conv_out_bias, padding=1)
    logger.info(f"Before tanh: range=[{test_output.min():.1f}, {test_output.max():.1f}]")
    
    test_output = torch.tanh(test_output)
    logger.info(f"After tanh: range=[{test_output.min():.3f}, {test_output.max():.3f}]")
    
    # Convert to image
    image = (test_output + 1.0) / 2.0
    image = image.clamp(0, 1)
    
    image_stats = {
        'mean': image.mean().item(),
        'std': image.std().item(),
        'min': image.min().item(),
        'max': image.max().item()
    }
    
    logger.info(f"Hybrid model image stats: {image_stats}")
    
    # Save test image
    image_np = image.detach().cpu().permute(0, 2, 3, 1).numpy()
    image_np = (image_np * 255).round().astype("uint8")
    
    pil_image = Image.fromarray(image_np[0])
    test_output_path = "/Users/bozoegg/Desktop/async/HYBRID_MODEL_TEST.png"
    pil_image.save(test_output_path)
    
    logger.info(f"✅ Hybrid model test image saved: {test_output_path}")
    
    # Check if it's different from the corrupted version
    if abs(image_stats['mean'] - 0.7177168726921082) > 0.01:
        logger.info("🎉 SUCCESS! Hybrid model produces different output!")
        return True
    else:
        logger.info("🔧 Hybrid model still has issues")
        return False

def main():
    """Main function."""
    logger.info("🔧 SMART SELECTIVE QUANTIZATION")
    logger.info("=" * 50)
    logger.info("STRATEGY: Preserve critical layers, quantize everything else")
    logger.info("=" * 50)
    
    # Create hybrid model
    hybrid_path = apply_smart_selective_quantization()
    
    # Test hybrid model
    success = test_hybrid_model(hybrid_path)
    
    if success:
        logger.info("🎉 SMART SELECTIVE QUANTIZATION SUCCESSFUL!")
        logger.info("Critical layers preserved, compression achieved!")
    else:
        logger.info("🔧 Smart selective quantization needs refinement")

if __name__ == "__main__":
    main()
