#!/usr/bin/env python3
"""
DEEP CORRUPTION ANALYSIS
Investigate exactly what's still corrupted in the "fixed" model.
"""

import torch
import logging
from pathlib import Path
import numpy as np
from safetensors.torch import safe_open

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def analyze_corruption_depth():
    """Analyze how deep the corruption goes."""
    logger.info("🔍 DEEP CORRUPTION ANALYSIS")
    
    # Load the "fixed" model
    fixed_path = "/Users/bozoegg/Desktop/async/fixed_corrupted_model.pt"
    fixed_data = torch.load(fixed_path, map_location='cpu')
    fixed_tensors = fixed_data['tensors']
    
    # Load original model for comparison
    original_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    original_tensors = {}
    with safe_open(original_path, framework='pt', device='cpu') as f:
        for key in f.keys():
            original_tensors[key] = f.get_tensor(key)
    
    logger.info(f"Fixed model: {len(fixed_tensors)} tensors")
    logger.info(f"Original model: {len(original_tensors)} tensors")
    
    # Compare ALL layers systematically
    corrupted_layers = []
    healthy_layers = []
    
    for key in original_tensors.keys():
        if key in fixed_tensors:
            original = original_tensors[key]
            fixed = fixed_tensors[key]
            
            # Check if it's still quantized (corrupted)
            if fixed.dtype == torch.uint8:
                corrupted_layers.append(key)
            elif original.shape != fixed.shape:
                corrupted_layers.append(key)
            else:
                # Compare values
                if original.dtype != fixed.dtype:
                    # Convert to same type for comparison
                    orig_float = original.float()
                    fixed_float = fixed.float()
                else:
                    orig_float = original
                    fixed_float = fixed
                
                diff = (orig_float - fixed_float).abs().mean()
                
                if diff > 1.0:  # Large difference indicates corruption
                    corrupted_layers.append(key)
                else:
                    healthy_layers.append(key)
    
    logger.info(f"📊 CORRUPTION ANALYSIS RESULTS:")
    logger.info(f"   Corrupted layers: {len(corrupted_layers)}")
    logger.info(f"   Healthy layers: {len(healthy_layers)}")
    logger.info(f"   Corruption percentage: {len(corrupted_layers)/len(original_tensors)*100:.1f}%")
    
    # Show some corrupted layers
    logger.info(f"\nSample corrupted layers:")
    for i, key in enumerate(corrupted_layers[:10]):
        original = original_tensors[key]
        fixed = fixed_tensors[key]
        logger.info(f"  {i+1}. {key}")
        logger.info(f"     Original: {original.shape} {original.dtype}")
        logger.info(f"     Fixed: {fixed.shape} {fixed.dtype}")
        
        if fixed.dtype == torch.uint8:
            logger.info(f"     Status: STILL QUANTIZED (corrupted)")
        else:
            diff = (original.float() - fixed.float()).abs().mean()
            logger.info(f"     Status: Large difference ({diff:.3f})")
    
    # Analyze VAE specifically
    logger.info(f"\nVAE CORRUPTION ANALYSIS:")
    vae_keys = [key for key in corrupted_layers if 'first_stage_model' in key]
    logger.info(f"   VAE corrupted layers: {len(vae_keys)}")
    
    # Show critical VAE layers
    vae_critical = [
        'first_stage_model.decoder.conv_in.weight',
        'first_stage_model.decoder.conv_in.bias', 
        'first_stage_model.decoder.conv_out.weight',
        'first_stage_model.decoder.conv_out.bias'
    ]
    
    for key in vae_critical:
        if key in corrupted_layers:
            logger.info(f"   ❌ CORRUPTED: {key}")
        elif key in healthy_layers:
            logger.info(f"   ✅ HEALTHY: {key}")
        else:
            logger.info(f"   ❓ MISSING: {key}")
    
    return corrupted_layers, healthy_layers

def test_original_vs_quantized_directly():
    """Test original vs quantized layers directly to see the impact."""
    logger.info("\n🔍 TESTING ORIGINAL VS QUANTIZED DIRECTLY")
    
    # Load original
    original_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    original_tensors = {}
    with safe_open(original_path, framework='pt', device='cpu') as f:
        for key in f.keys():
            original_tensors[key] = f.get_tensor(key)
    
    # Load corrupted
    corrupted_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    corrupted_data = torch.load(corrupted_path, map_location='cpu')
    corrupted_tensors = corrupted_data['tensors']
    
    # Test VAE conv_in specifically (this might be the real problem)
    conv_in_key = 'first_stage_model.decoder.conv_in.weight'
    
    if conv_in_key in original_tensors and conv_in_key in corrupted_tensors:
        original_conv_in = original_tensors[conv_in_key].float()
        corrupted_conv_in = corrupted_tensors[conv_in_key]
        
        logger.info(f"Conv_in comparison:")
        logger.info(f"  Original: {original_conv_in.shape} {original_conv_in.dtype}")
        logger.info(f"  Original range: [{original_conv_in.min():.6f}, {original_conv_in.max():.6f}]")
        logger.info(f"  Original mean: {original_conv_in.mean():.6f}, std: {original_conv_in.std():.6f}")
        
        logger.info(f"  Corrupted: {corrupted_conv_in.shape} {corrupted_conv_in.dtype}")
        logger.info(f"  Corrupted range: [{corrupted_conv_in.min()}, {corrupted_conv_in.max()}]")
        
        # Dequantize corrupted
        if corrupted_conv_in.dtype == torch.uint8:
            estimated_scale = 0.05  # conv layer
            max_quant = corrupted_conv_in.max().item()
            range_factor = max_quant / 127.0
            adjusted_scale = estimated_scale * range_factor
            dequantized_conv_in = (corrupted_conv_in.float() - 63.5) * adjusted_scale
            
            logger.info(f"  Dequantized: range=[{dequantized_conv_in.min():.6f}, {dequantized_conv_in.max():.6f}]")
            logger.info(f"  Dequantized mean: {dequantized_conv_in.mean():.6f}, std: {dequantized_conv_in.std():.6f}")
            
            # Compare
            diff = (original_conv_in - dequantized_conv_in).abs().mean()
            logger.info(f"  Difference: {diff:.6f}")
            
            if diff > 0.1:
                logger.error(f"  ❌ CONV_IN IS HEAVILY CORRUPTED!")
                logger.error(f"  This explains why the VAE output is still wrong")
                return True  # Conv_in is corrupted
            else:
                logger.info(f"  ✅ Conv_in is reasonably preserved")
                return False
    
    return False

def create_fully_fixed_model():
    """Create a model with ALL corrupted layers replaced."""
    logger.info("\n🔧 CREATING FULLY FIXED MODEL")
    
    # Load original
    original_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    original_tensors = {}
    with safe_open(original_path, framework='pt', device='cpu') as f:
        for key in f.keys():
            original_tensors[key] = f.get_tensor(key)
    
    # Load corrupted for the non-critical layers
    corrupted_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    corrupted_data = torch.load(corrupted_path, map_location='cpu')
    corrupted_tensors = corrupted_data['tensors']
    
    # Define ALL critical layers that should use original weights
    critical_layers = [
        # VAE decoder layers (all of them)
        'first_stage_model.decoder.conv_in.weight',
        'first_stage_model.decoder.conv_in.bias',
        'first_stage_model.decoder.conv_out.weight', 
        'first_stage_model.decoder.conv_out.bias',
        # UNet output layers
        'model.diffusion_model.input_blocks.0.0.weight',
        'model.diffusion_model.input_blocks.0.0.bias',
        'model.diffusion_model.out.2.weight',
        'model.diffusion_model.out.2.bias',
        # Add any mid-block layers that might be critical
    ]
    
    # Find additional VAE layers that might be critical
    vae_decoder_keys = [key for key in original_tensors.keys() if 'first_stage_model.decoder' in key]
    critical_layers.extend(vae_decoder_keys)  # Include ALL VAE decoder layers
    
    # Remove duplicates
    critical_layers = list(set(critical_layers))
    
    logger.info(f"Using original weights for {len(critical_layers)} critical layers")
    
    # Create fully fixed model
    fully_fixed_tensors = {}
    replaced_count = 0
    compressed_count = 0
    
    for key in original_tensors.keys():
        if key in critical_layers:
            # Use original weight
            fully_fixed_tensors[key] = original_tensors[key].float()
            replaced_count += 1
        elif key in corrupted_tensors:
            # Use compressed weight
            fully_fixed_tensors[key] = corrupted_tensors[key]
            compressed_count += 1
        else:
            # Fallback to original
            fully_fixed_tensors[key] = original_tensors[key].float()
            replaced_count += 1
    
    logger.info(f"📊 Fully Fixed Model:")
    logger.info(f"   Original weights: {replaced_count}")
    logger.info(f"   Compressed weights: {compressed_count}")
    logger.info(f"   Total: {len(fully_fixed_tensors)}")
    
    # Save fully fixed model
    fully_fixed_data = {
        'tensors': fully_fixed_tensors,
        'metadata': {
            'compression_type': 'fully_fixed',
            'critical_layers_count': len(critical_layers),
            'replaced_count': replaced_count,
            'compressed_count': compressed_count
        }
    }
    
    fully_fixed_path = "/Users/bozoegg/Desktop/async/fully_fixed_model.pt"
    torch.save(fully_fixed_data, fully_fixed_path, _use_new_zipfile_serialization=True)
    
    # Check file size
    original_file_size = Path(original_path).stat().st_size / (1024 * 1024)
    fully_fixed_file_size = Path(fully_fixed_path).stat().st_size / (1024 * 1024)
    
    logger.info(f"📁 File Size Analysis:")
    logger.info(f"   Original: {original_file_size:.1f}MB")
    logger.info(f"   Fully Fixed: {fully_fixed_file_size:.1f}MB")
    logger.info(f"   Size reduction: {((original_file_size - fully_fixed_file_size) / original_file_size * 100):.1f}%")
    
    logger.info(f"✅ Fully fixed model saved: {fully_fixed_path}")
    
    return fully_fixed_path

def main():
    """Main analysis function."""
    logger.info("🔍 DEEP CORRUPTION ANALYSIS")
    logger.info("=" * 50)
    
    # Analyze corruption depth
    corrupted_layers, healthy_layers = analyze_corruption_depth()
    
    # Test if conv_in is the real problem
    conv_in_corrupted = test_original_vs_quantized_directly()
    
    if conv_in_corrupted or len(corrupted_layers) > 100:
        logger.info("🔧 CORRUPTION IS DEEPER THAN EXPECTED")
        logger.info("Creating fully fixed model with all critical layers restored...")
        
        fully_fixed_path = create_fully_fixed_model()
        logger.info(f"✅ Fully fixed model created: {fully_fixed_path}")
        
        logger.info("\n🧪 Test this model with:")
        logger.info(f"   python test_fixed_model_6_steps.py")
        logger.info(f"   (but update the path to: {fully_fixed_path})")
    else:
        logger.info("🔧 Corruption seems limited - the fix should have worked")
        logger.info("The issue might be elsewhere in the pipeline")

if __name__ == "__main__":
    main()
