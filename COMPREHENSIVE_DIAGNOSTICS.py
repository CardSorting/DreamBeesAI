#!/usr/bin/env python3
"""
COMPREHENSIVE DIAGNOSTICS - Stop pipeline whack-a-mole and understand the root issues.
"""

import torch
import logging
from pathlib import Path
import numpy as np
from PIL import Image

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def smart_dequantize_tensor(tensor, key=""):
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

def load_dequantized_compressed_model():
    """Load and dequantize the compressed model."""
    logger.info("Loading compressed model for diagnostics...")
    
    compressed_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    compressed_data = torch.load(compressed_path, map_location='cpu')
    compressed_tensors = compressed_data['tensors']
    
    dequantized_tensors = {}
    for key, tensor in compressed_tensors.items():
        dequantized_tensors[key] = smart_dequantize_tensor(tensor, key)
    
    logger.info(f"Dequantized {len(dequantized_tensors)} tensors")
    return dequantized_tensors

def diagnostic_1_weight_health():
    """Diagnostic 1: Are the dequantized weights healthy?"""
    logger.info("🔍 DIAGNOSTIC 1: WEIGHT HEALTH ANALYSIS")
    
    state_dict = load_dequantized_compressed_model()
    
    # Analyze key weight distributions
    key_weights = [
        'model.diffusion_model.input_blocks.0.0.weight',  # UNet conv_in
        'model.diffusion_model.out.2.weight',  # UNet conv_out
        'first_stage_model.decoder.conv_in.weight',  # VAE conv_in
        'first_stage_model.decoder.conv_out.weight',  # VAE conv_out
        'conditioner.embedders.0.transformer.text_model.embeddings.token_embedding.weight',  # Text embeddings
    ]
    
    for key in key_weights:
        if key in state_dict:
            tensor = state_dict[key]
            stats = {
                'shape': tensor.shape,
                'mean': tensor.mean().item(),
                'std': tensor.std().item(),
                'min': tensor.min().item(),
                'max': tensor.max().item(),
                'zeros': (tensor == 0).sum().item(),
                'total': tensor.numel()
            }
            
            logger.info(f"\n{key}:")
            logger.info(f"  Shape: {stats['shape']}")
            logger.info(f"  Range: [{stats['min']:.3f}, {stats['max']:.3f}]")
            logger.info(f"  Mean: {stats['mean']:.6f}, Std: {stats['std']:.6f}")
            logger.info(f"  Zeros: {stats['zeros']}/{stats['total']} ({100*stats['zeros']/stats['total']:.1f}%)")
            
            # Health check
            if stats['std'] < 0.001:
                logger.warning(f"  ⚠️ Very low variance - may be over-compressed")
            elif stats['zeros'] > stats['total'] * 0.9:
                logger.warning(f"  ⚠️ Too many zeros - may be over-pruned")
            else:
                logger.info(f"  ✅ Healthy weight distribution")

def diagnostic_2_numerical_ranges():
    """Diagnostic 2: Are we hitting numerical overflow/underflow?"""
    logger.info("\n🔍 DIAGNOSTIC 2: NUMERICAL RANGE ANALYSIS")
    
    state_dict = load_dequantized_compressed_model()
    
    # Test the full pipeline with range monitoring
    test_latent = torch.randn(1, 4, 128, 128) * 1000  # Typical UNet output magnitude
    
    logger.info(f"Input latent range: [{test_latent.min():.1f}, {test_latent.max():.1f}]")
    
    # VAE processing with range monitoring
    conv_in_weight = state_dict['first_stage_model.decoder.conv_in.weight']
    conv_in_bias = state_dict['first_stage_model.decoder.conv_in.bias']
    conv_out_weight = state_dict['first_stage_model.decoder.conv_out.weight']
    conv_out_bias = state_dict['first_stage_model.decoder.conv_out.bias']
    
    # Step 1: Scaling
    x = test_latent / 0.13025
    logger.info(f"After scaling: range=[{x.min():.1f}, {x.max():.1f}], mean={x.mean():.1f}")
    
    # Step 2: Conv in
    x = torch.nn.functional.conv2d(x, conv_in_weight, conv_in_bias, padding=1)
    logger.info(f"After conv_in: range=[{x.min():.1f}, {x.max():.1f}], mean={x.mean():.1f}")
    
    # Check for numerical issues
    if torch.isnan(x).any():
        logger.error("  ❌ NaN detected after conv_in!")
    if torch.isinf(x).any():
        logger.error("  ❌ Inf detected after conv_in!")
    if x.abs().max() > 1e6:
        logger.warning(f"  ⚠️ Very large values detected: {x.abs().max():.1e}")
    
    # Step 3: Activation
    x = torch.nn.functional.silu(x)
    logger.info(f"After silu: range=[{x.min():.1f}, {x.max():.1f}], mean={x.mean():.1f}")
    
    # Step 4: Channel reduction
    if x.shape[1] == 512:
        x_reshaped = x.view(x.shape[0], 128, 4, x.shape[2], x.shape[3])
        x_mean = x_reshaped.mean(dim=2)
        x_max = x_reshaped.max(dim=2)[0]
        
        logger.info(f"Channel reduction options:")
        logger.info(f"  Mean pooling: range=[{x_mean.min():.1f}, {x_mean.max():.1f}]")
        logger.info(f"  Max pooling: range=[{x_max.min():.1f}, {x_max.max():.1f}]")
        
        x = x_max  # Use max pooling
    
    # Step 5: Conv out
    logger.info(f"Before conv_out: range=[{x.min():.1f}, {x.max():.1f}], shape={x.shape}")
    logger.info(f"Conv_out weight: range=[{conv_out_weight.min():.3f}, {conv_out_weight.max():.3f}]")
    logger.info(f"Conv_out bias: {conv_out_bias}")
    
    x = torch.nn.functional.conv2d(x, conv_out_weight, conv_out_bias, padding=1)
    logger.info(f"After conv_out: range=[{x.min():.1f}, {x.max():.1f}], mean={x.mean():.1f}")
    
    # Check for numerical issues
    if torch.isnan(x).any():
        logger.error("  ❌ NaN detected after conv_out!")
    if torch.isinf(x).any():
        logger.error("  ❌ Inf detected after conv_out!")
    if x.abs().max() > 1e6:
        logger.warning(f"  ⚠️ Very large values before tanh: {x.abs().max():.1e}")
    
    # Step 6: Tanh
    x = torch.tanh(x)
    logger.info(f"After tanh: range=[{x.min():.3f}, {x.max():.3f}], mean={x.mean():.3f}")
    
    # Step 7: Image conversion
    image = (x + 1.0) / 2.0
    image = image.clamp(0, 1)
    logger.info(f"Final image: range=[{image.min():.3f}, {image.max():.3f}], mean={image.mean():.3f}")
    
    return image

def diagnostic_3_compare_original_vs_compressed():
    """Diagnostic 3: Compare original vs compressed model behavior."""
    logger.info("\n🔍 DIAGNOSTIC 3: ORIGINAL VS COMPRESSED COMPARISON")
    
    # Load compressed model
    compressed_state_dict = load_dequantized_compressed_model()
    
    # Try to load original model for comparison
    try:
        from safetensors.torch import safe_open
        original_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
        
        logger.info("Loading original model for comparison...")
        original_state_dict = {}
        
        with safe_open(original_path, framework='pt', device='cpu') as f:
            for key in f.keys():
                original_state_dict[key] = f.get_tensor(key)
        
        logger.info(f"Loaded {len(original_state_dict)} original tensors")
        
        # Compare key weights
        comparison_keys = [
            'first_stage_model.decoder.conv_out.weight',
            'first_stage_model.decoder.conv_out.bias',
        ]
        
        for key in comparison_keys:
            if key in original_state_dict and key in compressed_state_dict:
                orig = original_state_dict[key]
                comp = compressed_state_dict[key]
                
                logger.info(f"\n{key} comparison:")
                logger.info(f"  Original: shape={orig.shape}, mean={orig.mean():.6f}, std={orig.std():.6f}")
                logger.info(f"  Compressed: shape={comp.shape}, mean={comp.mean():.6f}, std={comp.std():.6f}")
                
                # Calculate difference
                if orig.shape == comp.shape:
                    diff = (orig - comp).abs().mean()
                    logger.info(f"  Difference: {diff:.6f}")
                    
                    if diff > 1.0:
                        logger.warning(f"  ⚠️ Large difference - compression may have corrupted this layer")
                    else:
                        logger.info(f"  ✅ Reasonable difference")
                else:
                    logger.warning(f"  ⚠️ Shape mismatch!")
        
        # Test original VAE conv_out
        logger.info("\nTesting original VAE conv_out:")
        test_input = torch.randn(1, 128, 128, 128) * 10
        
        orig_conv_out_weight = original_state_dict['first_stage_model.decoder.conv_out.weight']
        orig_conv_out_bias = original_state_dict['first_stage_model.decoder.conv_out.bias']
        
        orig_output = torch.nn.functional.conv2d(test_input, orig_conv_out_weight, orig_conv_out_bias, padding=1)
        orig_output = torch.tanh(orig_output)
        
        logger.info(f"Original VAE output: range=[{orig_output.min():.3f}, {orig_output.max():.3f}], mean={orig_output.mean():.3f}")
        
        # Test compressed VAE conv_out
        logger.info("Testing compressed VAE conv_out:")
        comp_conv_out_weight = compressed_state_dict['first_stage_model.decoder.conv_out.weight']
        comp_conv_out_bias = compressed_state_dict['first_stage_model.decoder.conv_out.bias']
        
        comp_output = torch.nn.functional.conv2d(test_input, comp_conv_out_weight, comp_conv_out_bias, padding=1)
        comp_output = torch.tanh(comp_output)
        
        logger.info(f"Compressed VAE output: range=[{comp_output.min():.3f}, {comp_output.max():.3f}], mean={comp_output.mean():.3f}")
        
        # Compare outputs
        output_diff = (orig_output - comp_output).abs().mean()
        logger.info(f"VAE output difference: {output_diff:.6f}")
        
    except Exception as e:
        logger.warning(f"Could not load original model for comparison: {e}")

def diagnostic_4_step_by_step_failure_point():
    """Diagnostic 4: Find exactly where the pipeline fails."""
    logger.info("\n🔍 DIAGNOSTIC 4: STEP-BY-STEP FAILURE POINT ANALYSIS")
    
    state_dict = load_dequantized_compressed_model()
    
    # Start with a simple, controlled input
    test_latent = torch.randn(1, 4, 128, 128) * 0.5  # Moderate values
    logger.info(f"Starting with controlled latent: mean={test_latent.mean():.3f}, std={test_latent.std():.3f}")
    
    # VAE step by step
    conv_in_weight = state_dict['first_stage_model.decoder.conv_in.weight']
    conv_in_bias = state_dict['first_stage_model.decoder.conv_in.bias']
    conv_out_weight = state_dict['first_stage_model.decoder.conv_out.weight']
    conv_out_bias = state_dict['first_stage_model.decoder.conv_out.bias']
    
    checkpoint_data = {}
    
    # Checkpoint 1: After scaling
    x = test_latent / 0.13025
    checkpoint_data['after_scaling'] = {
        'mean': x.mean().item(),
        'std': x.std().item(),
        'min': x.min().item(),
        'max': x.max().item(),
        'has_nan': torch.isnan(x).any().item(),
        'has_inf': torch.isinf(x).any().item()
    }
    
    # Checkpoint 2: After conv_in
    x = torch.nn.functional.conv2d(x, conv_in_weight, conv_in_bias, padding=1)
    checkpoint_data['after_conv_in'] = {
        'mean': x.mean().item(),
        'std': x.std().item(),
        'min': x.min().item(),
        'max': x.max().item(),
        'has_nan': torch.isnan(x).any().item(),
        'has_inf': torch.isinf(x).any().item()
    }
    
    # Checkpoint 3: After activation
    x = torch.nn.functional.silu(x)
    checkpoint_data['after_silu'] = {
        'mean': x.mean().item(),
        'std': x.std().item(),
        'min': x.min().item(),
        'max': x.max().item(),
        'has_nan': torch.isnan(x).any().item(),
        'has_inf': torch.isinf(x).any().item()
    }
    
    # Checkpoint 4: After channel reduction
    if x.shape[1] == 512:
        x_reshaped = x.view(x.shape[0], 128, 4, x.shape[2], x.shape[3])
        x = x_reshaped.max(dim=2)[0]
        checkpoint_data['after_channel_reduction'] = {
            'mean': x.mean().item(),
            'std': x.std().item(),
            'min': x.min().item(),
            'max': x.max().item(),
            'has_nan': torch.isnan(x).any().item(),
            'has_inf': torch.isinf(x).any().item()
        }
    
    # Checkpoint 5: After conv_out (BEFORE tanh)
    x_before_tanh = torch.nn.functional.conv2d(x, conv_out_weight, conv_out_bias, padding=1)
    checkpoint_data['before_tanh'] = {
        'mean': x_before_tanh.mean().item(),
        'std': x_before_tanh.std().item(),
        'min': x_before_tanh.min().item(),
        'max': x_before_tanh.max().item(),
        'has_nan': torch.isnan(x_before_tanh).any().item(),
        'has_inf': torch.isinf(x_before_tanh).any().item()
    }
    
    # Checkpoint 6: After tanh
    x = torch.tanh(x_before_tanh)
    checkpoint_data['after_tanh'] = {
        'mean': x.mean().item(),
        'std': x.std().item(),
        'min': x.min().item(),
        'max': x.max().item(),
        'has_nan': torch.isnan(x).any().item(),
        'has_inf': torch.isinf(x).any().item()
    }
    
    # Checkpoint 7: Final image
    image = (x + 1.0) / 2.0
    image = image.clamp(0, 1)
    checkpoint_data['final_image'] = {
        'mean': image.mean().item(),
        'std': image.std().item(),
        'min': image.min().item(),
        'max': image.max().item(),
        'has_nan': torch.isnan(image).any().item(),
        'has_inf': torch.isinf(image).any().item()
    }
    
    # Print all checkpoints
    logger.info("\nSTEP-BY-STEP CHECKPOINT ANALYSIS:")
    for step, data in checkpoint_data.items():
        logger.info(f"\n{step}:")
        logger.info(f"  Range: [{data['min']:.6f}, {data['max']:.6f}]")
        logger.info(f"  Mean: {data['mean']:.6f}, Std: {data['std']:.6f}")
        logger.info(f"  NaN: {data['has_nan']}, Inf: {data['has_inf']}")
        
        # Identify failure points
        if data['has_nan'] or data['has_inf']:
            logger.error(f"  ❌ FAILURE POINT: {step} has numerical issues!")
        elif data['std'] < 1e-6:
            logger.warning(f"  ⚠️ POTENTIAL ISSUE: {step} has very low variance")
        elif abs(data['max'] - data['min']) < 1e-6:
            logger.warning(f"  ⚠️ POTENTIAL ISSUE: {step} has no variation")
    
    return checkpoint_data

def diagnostic_5_quantization_corruption():
    """Diagnostic 5: Check if quantization corrupted critical layers."""
    logger.info("\n🔍 DIAGNOSTIC 5: QUANTIZATION CORRUPTION ANALYSIS")
    
    # Load original quantized tensors (before dequantization)
    compressed_path = "/Users/bozoegg/Desktop/async/fixed_output/processed_model_compressed.pt"
    compressed_data = torch.load(compressed_path, map_location='cpu')
    compressed_tensors = compressed_data['tensors']
    
    # Check critical layers for quantization artifacts
    critical_layers = [
        'first_stage_model.decoder.conv_out.weight',
        'first_stage_model.decoder.conv_out.bias',
        'model.diffusion_model.out.2.weight',
        'model.diffusion_model.out.2.bias',
    ]
    
    for key in critical_layers:
        if key in compressed_tensors:
            quantized = compressed_tensors[key]
            dequantized = smart_dequantize_tensor(quantized, key)
            
            logger.info(f"\n{key}:")
            logger.info(f"  Quantized: dtype={quantized.dtype}, range=[{quantized.min()}, {quantized.max()}]")
            logger.info(f"  Dequantized: range=[{dequantized.min():.6f}, {dequantized.max():.6f}]")
            
            # Check quantization quality
            unique_quantized = torch.unique(quantized).numel()
            total_elements = quantized.numel()
            
            logger.info(f"  Quantization quality: {unique_quantized}/{total_elements} unique values ({100*unique_quantized/total_elements:.1f}%)")
            
            if unique_quantized < total_elements * 0.1:
                logger.warning(f"  ⚠️ Very low quantization resolution - may be over-compressed")
            elif unique_quantized < 10:
                logger.error(f"  ❌ Extremely low quantization resolution - layer is corrupted")
            else:
                logger.info(f"  ✅ Reasonable quantization resolution")

def diagnostic_6_architecture_mismatch():
    """Diagnostic 6: Check for fundamental architecture mismatches."""
    logger.info("\n🔍 DIAGNOSTIC 6: ARCHITECTURE MISMATCH ANALYSIS")
    
    state_dict = load_dequantized_compressed_model()
    
    # Check if we're missing critical components
    required_components = {
        'UNet conv_in': 'model.diffusion_model.input_blocks.0.0.weight',
        'UNet conv_out': 'model.diffusion_model.out.2.weight',
        'VAE conv_in': 'first_stage_model.decoder.conv_in.weight',
        'VAE conv_out': 'first_stage_model.decoder.conv_out.weight',
        'Text embeddings L': 'conditioner.embedders.0.transformer.text_model.embeddings.token_embedding.weight',
        'Text embeddings G': 'conditioner.embedders.1.model.token_embedding.weight',
    }
    
    missing_components = []
    for component, key in required_components.items():
        if key in state_dict:
            tensor = state_dict[key]
            logger.info(f"✅ {component}: {tensor.shape}")
        else:
            logger.error(f"❌ {component}: MISSING")
            missing_components.append(component)
    
    if missing_components:
        logger.error(f"CRITICAL: Missing {len(missing_components)} required components!")
        return False
    
    # Check dimension compatibility
    vae_conv_in = state_dict['first_stage_model.decoder.conv_in.weight']
    vae_conv_out = state_dict['first_stage_model.decoder.conv_out.weight']
    
    logger.info(f"\nDimension compatibility check:")
    logger.info(f"  VAE conv_in: {vae_conv_in.shape} (expects 4 input channels)")
    logger.info(f"  VAE conv_out: {vae_conv_out.shape} (outputs 3 RGB channels)")
    
    # The issue: conv_in produces 512 channels, conv_out expects 128
    logger.info(f"  Channel flow: 4 -> {vae_conv_in.shape[0]} -> ??? -> {vae_conv_out.shape[1]} -> 3")
    logger.info(f"  MISMATCH: {vae_conv_in.shape[0]} channels -> {vae_conv_out.shape[1]} channels")
    logger.info(f"  Missing: {vae_conv_in.shape[0] - vae_conv_out.shape[1]} channels worth of processing")
    
    return True

def main():
    """Run comprehensive diagnostics."""
    logger.info("🔍 COMPREHENSIVE DIAGNOSTICS - NO MORE PIPELINE WHACK-A-MOLE")
    logger.info("=" * 70)
    
    # Run all diagnostics
    diagnostic_1_weight_health()
    
    numerical_result = diagnostic_2_numerical_ranges()
    
    diagnostic_3_compare_original_vs_compressed()
    
    architecture_ok = diagnostic_6_architecture_mismatch()
    
    diagnostic_5_quantization_corruption()
    
    logger.info("\n" + "="*70)
    logger.info("🎯 DIAGNOSTIC SUMMARY")
    logger.info("This analysis should reveal the fundamental issues preventing proper diffusion.")

if __name__ == "__main__":
    main()
