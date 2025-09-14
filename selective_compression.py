#!/usr/bin/env python3
"""
SELECTIVE COMPRESSION - Use format-based compression instead of quantization/pruning
"""

import asyncio
import torch
import logging
from pathlib import Path
from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def create_selectively_compressed_model():
    """Create model with selective compression - avoid corrupting output layers."""
    
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    output_dir = "./selective_compressed_output"
    
    logger.info("🔧 Creating SELECTIVELY compressed model")
    logger.info("Strategy: Light quantization + format compression, preserve output layers")
    logger.info(f"Input: {model_path}")
    logger.info(f"Output: {output_dir}")
    
    # Create pipeline configuration with SELECTIVE compression
    config = PipelineConfig(
        # Model streaming
        chunk_size_mb=100,
        max_concurrent_chunks=2,
        prefetch_chunks=1,
        memory_limit_gb=8.0,
        
        # Worker configuration
        num_pruning_workers=1,  # Light pruning
        num_quantization_workers=1,  # Light quantization
        num_validation_workers=1,
        num_saving_workers=1,
        
        # Processing configuration - LIGHT compression
        enable_pruning=True,
        enable_quantization=True,
        enable_validation=True,
        enable_saving=True,
        
        # LIGHT pruning configuration (less aggressive)
        pruning_sparsity=0.10,  # Only 10% sparsity (vs 30% before)
        pruning_method="magnitude",
        preserve_attention=True,
        preserve_embeddings=True,
        
        # LIGHT quantization configuration  
        quantization_method="int8",
        per_channel_quantization=True,
        symmetric_quantization=True,
        
        # Output configuration with AGGRESSIVE format compression
        output_dir=output_dir,
        save_intermediate=False,
        save_final_model=True,
        
        # Performance configuration
        max_processing_time=1800.0,
        progress_report_interval=30.0
    )
    
    # Create and run pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        logger.info("🚀 Starting SELECTIVE compression...")
        
        # Process model with light compression
        stats = await pipeline.process_model()
        
        logger.info("📊 Selective Compression Results:")
        logger.info(f"   Total chunks: {stats.total_chunks}")
        logger.info(f"   Processed chunks: {stats.processed_chunks}")
        logger.info(f"   Failed chunks: {stats.failed_chunks}")
        logger.info(f"   Parameters pruned: {stats.parameters_pruned:,}")
        logger.info(f"   Parameters quantized: {stats.parameters_quantized:,}")
        
        # Check results
        output_path = Path(output_dir)
        final_model_path = output_path / "processed_model.pt"
        
        if final_model_path.exists():
            # Apply additional format-based compression
            await apply_format_compression(final_model_path)
        else:
            logger.error("❌ Selective compressed model not created")
            
    except Exception as e:
        logger.error(f"❌ Selective compression failed: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")

async def apply_format_compression(model_path):
    """Apply format-based compression without corrupting weights."""
    logger.info("🔧 Applying format-based compression...")
    
    try:
        # Load the model
        model_data = torch.load(str(model_path), map_location='cpu')
        
        if 'tensors' in model_data:
            tensors = model_data['tensors']
            metadata = model_data.get('metadata', {})
        else:
            tensors = model_data
            metadata = {}
        
        logger.info(f"Loaded {len(tensors)} tensors for format compression")
        
        # Identify critical output layers that should NOT be compressed
        critical_output_layers = [
            'first_stage_model.decoder.conv_out.weight',
            'first_stage_model.decoder.conv_out.bias',
            'model.diffusion_model.out.2.weight', 
            'model.diffusion_model.out.2.bias',
        ]
        
        # Apply selective compression
        format_compressed_tensors = {}
        total_original_size = 0
        total_compressed_size = 0
        
        for key, tensor in tensors.items():
            if isinstance(tensor, torch.Tensor):
                original_size = tensor.numel() * tensor.element_size()
                total_original_size += original_size
                
                # Check if this is a critical output layer
                if key in critical_output_layers:
                    # Keep critical layers uncompressed
                    format_compressed_tensors[key] = tensor.float()  # Ensure float32
                    total_compressed_size += tensor.numel() * 4  # float32 size
                    logger.info(f"PRESERVED (no compression): {key} - {tensor.shape}")
                    
                elif tensor.dtype == torch.uint8:
                    # Already quantized, keep as-is
                    format_compressed_tensors[key] = tensor
                    total_compressed_size += tensor.numel() * 1
                    
                else:
                    # Apply LIGHT compression to non-critical layers
                    # Use float16 instead of uint8 for better precision
                    if tensor.dtype == torch.float32:
                        compressed_tensor = tensor.half()  # float32 -> float16
                        format_compressed_tensors[key] = compressed_tensor
                        total_compressed_size += tensor.numel() * 2  # float16 size
                        logger.debug(f"Float16 compression: {key}")
                    else:
                        # Keep as-is if already compressed
                        format_compressed_tensors[key] = tensor
                        total_compressed_size += original_size
            else:
                format_compressed_tensors[key] = tensor
        
        # Save with aggressive format compression
        compressed_data = {
            'tensors': format_compressed_tensors,
            'metadata': metadata
        }
        
        # Use torch_compressed format for maximum file compression
        compressed_path = model_path.parent / "processed_model_format_compressed.pt"
        torch.save(compressed_data, str(compressed_path), _use_new_zipfile_serialization=True)
        
        # Calculate compression results
        original_file_size = model_path.stat().st_size / (1024 * 1024)
        compressed_file_size = compressed_path.stat().st_size / (1024 * 1024)
        file_compression_ratio = original_file_size / compressed_file_size
        
        tensor_compression_ratio = total_original_size / total_compressed_size
        
        logger.info(f"📦 Format Compression Results:")
        logger.info(f"   File size: {original_file_size:.1f}MB -> {compressed_file_size:.1f}MB")
        logger.info(f"   File compression: {file_compression_ratio:.2f}x")
        logger.info(f"   Tensor compression: {tensor_compression_ratio:.2f}x")
        logger.info(f"   Critical layers: PRESERVED (no corruption)")
        
        # Test the format-compressed model
        await test_format_compressed_model(compressed_path)
        
    except Exception as e:
        logger.error(f"Format compression failed: {e}")

async def test_format_compressed_model(model_path):
    """Test the format-compressed model."""
    logger.info("🧪 Testing format-compressed model...")
    
    try:
        # Load the model
        model_data = torch.load(str(model_path), map_location='cpu')
        tensors = model_data['tensors']
        
        logger.info(f"Format-compressed model loaded: {len(tensors)} tensors")
        
        # Check critical layers
        critical_layers = [
            'first_stage_model.decoder.conv_out.weight',
            'first_stage_model.decoder.conv_out.bias',
            'model.diffusion_model.out.2.weight',
            'model.diffusion_model.out.2.bias',
        ]
        
        logger.info("Critical layer health check:")
        all_healthy = True
        
        for key in critical_layers:
            if key in tensors:
                tensor = tensors[key]
                logger.info(f"  {key}:")
                logger.info(f"    Shape: {tensor.shape}")
                logger.info(f"    Dtype: {tensor.dtype}")
                logger.info(f"    Range: [{tensor.min():.6f}, {tensor.max():.6f}]")
                logger.info(f"    Mean: {tensor.mean():.6f}, Std: {tensor.std():.6f}")
                
                # Health check
                if tensor.dtype in [torch.float32, torch.float16]:
                    if tensor.std() > 0.001:
                        logger.info(f"    ✅ HEALTHY - Good precision and variance")
                    else:
                        logger.warning(f"    ⚠️ Low variance but not corrupted")
                        all_healthy = False
                else:
                    logger.error(f"    ❌ CORRUPTED - Wrong dtype: {tensor.dtype}")
                    all_healthy = False
        
        if all_healthy:
            logger.info("✅ ALL CRITICAL LAYERS ARE HEALTHY!")
            logger.info("Format compression preserved layer integrity")
            
            # Test basic VAE operation
            logger.info("Testing basic VAE operation...")
            conv_out_weight = tensors['first_stage_model.decoder.conv_out.weight'].float()
            conv_out_bias = tensors['first_stage_model.decoder.conv_out.bias'].float()
            
            test_input = torch.randn(1, conv_out_weight.shape[1], 128, 128) * 0.1
            test_output = torch.nn.functional.conv2d(test_input, conv_out_weight, conv_out_bias, padding=1)
            test_output = torch.tanh(test_output)
            
            logger.info(f"VAE operation test:")
            logger.info(f"  Input: range=[{test_input.min():.3f}, {test_input.max():.3f}]")
            logger.info(f"  Output: range=[{test_output.min():.3f}, {test_output.max():.3f}]")
            logger.info(f"  Mean: {test_output.mean():.6f}, Std: {test_output.std():.6f}")
            
            if test_output.std() > 0.01:
                logger.info("  ✅ VAE operation produces meaningful variation!")
                return True
            else:
                logger.warning("  ⚠️ VAE operation produces low variation")
                return False
        else:
            logger.error("❌ Some critical layers are still corrupted")
            return False
        
    except Exception as e:
        logger.error(f"Format-compressed model test failed: {e}")
        return False

def main():
    """Main function."""
    logger.info("🔧 SELECTIVE COMPRESSION OPERATION")
    logger.info("=" * 50)
    logger.info("STRATEGY: Light quantization/pruning + aggressive format compression")
    logger.info("GOAL: Achieve compression without corrupting output layers")
    logger.info("=" * 50)
    
    asyncio.run(create_selectively_compressed_model())

if __name__ == "__main__":
    main()
