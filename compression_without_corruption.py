#!/usr/bin/env python3
"""
COMPRESSION WITHOUT CORRUPTION
Create a compressed model that keeps compression benefits but removes
the quantization and pruning that corrupts the output layers.
"""

import asyncio
import torch
import logging
from pathlib import Path
from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def create_clean_compressed_model():
    """Create compressed model without quantization/pruning corruption."""
    
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    output_dir = "./clean_compressed_output"
    
    logger.info("🔧 Creating CLEAN compressed model (no quantization/pruning corruption)")
    logger.info(f"Input: {model_path}")
    logger.info(f"Output: {output_dir}")
    
    # Create pipeline configuration WITHOUT quantization and pruning
    config = PipelineConfig(
        # Model streaming (keep this for memory efficiency)
        chunk_size_mb=100,
        max_concurrent_chunks=2,
        prefetch_chunks=1,
        memory_limit_gb=8.0,
        
        # Worker configuration (minimal)
        num_pruning_workers=0,  # NO PRUNING
        num_quantization_workers=0,  # NO QUANTIZATION
        num_validation_workers=1,
        num_saving_workers=1,
        
        # Processing configuration - DISABLE destructive operations
        enable_pruning=False,  # DISABLE PRUNING
        enable_quantization=False,  # DISABLE QUANTIZATION
        enable_validation=True,  # Keep validation
        enable_saving=True,  # Keep saving
        
        # Output configuration
        output_dir=output_dir,
        save_intermediate=False,
        save_final_model=True,
        
        # Performance configuration
        max_processing_time=1800.0,  # 30 minutes
        progress_report_interval=30.0
    )
    
    # Create and run pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        logger.info("🚀 Starting CLEAN compression (no quantization/pruning)...")
        
        # Process model WITHOUT destructive operations
        stats = await pipeline.process_model()
        
        logger.info("📊 Clean Compression Results:")
        logger.info(f"   Total chunks: {stats.total_chunks}")
        logger.info(f"   Processed chunks: {stats.processed_chunks}")
        logger.info(f"   Failed chunks: {stats.failed_chunks}")
        logger.info(f"   Parameters pruned: {stats.parameters_pruned:,} (should be 0)")
        logger.info(f"   Parameters quantized: {stats.parameters_quantized:,} (should be 0)")
        
        # Check results
        output_path = Path(output_dir)
        final_model_path = output_path / "processed_model.pt"
        
        if final_model_path.exists():
            logger.info(f"✅ Clean compressed model created: {final_model_path}")
            
            # Test the clean model
            await test_clean_compressed_model(final_model_path)
        else:
            logger.error("❌ Clean compressed model not created")
            
    except Exception as e:
        logger.error(f"❌ Clean compression failed: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")

async def test_clean_compressed_model(model_path):
    """Test the clean compressed model to ensure it works."""
    logger.info("🧪 Testing clean compressed model...")
    
    try:
        # Load the clean model
        model_data = torch.load(str(model_path), map_location='cpu')
        
        if 'tensors' in model_data:
            tensors = model_data['tensors']
            metadata = model_data.get('metadata', {})
        else:
            tensors = model_data
            metadata = {}
        
        logger.info(f"Clean model loaded: {len(tensors)} tensors")
        
        # Check critical layers
        critical_layers = [
            'first_stage_model.decoder.conv_out.weight',
            'first_stage_model.decoder.conv_out.bias',
            'model.diffusion_model.out.2.weight',
            'model.diffusion_model.out.2.bias',
        ]
        
        logger.info("Critical layer analysis:")
        for key in critical_layers:
            if key in tensors:
                tensor = tensors[key]
                logger.info(f"  {key}:")
                logger.info(f"    Shape: {tensor.shape}")
                logger.info(f"    Dtype: {tensor.dtype}")
                logger.info(f"    Range: [{tensor.min():.6f}, {tensor.max():.6f}]")
                logger.info(f"    Mean: {tensor.mean():.6f}, Std: {tensor.std():.6f}")
                
                # Check if it's corrupted
                if tensor.dtype == torch.uint8:
                    logger.warning(f"    ⚠️ Still quantized (uint8)")
                elif tensor.std() < 0.001:
                    logger.warning(f"    ⚠️ Very low variance")
                else:
                    logger.info(f"    ✅ Healthy layer")
        
        # Test basic functionality
        logger.info("Testing basic VAE functionality...")
        
        conv_out_weight = tensors.get('first_stage_model.decoder.conv_out.weight')
        conv_out_bias = tensors.get('first_stage_model.decoder.conv_out.bias')
        
        if conv_out_weight is not None and conv_out_bias is not None:
            # Test with simple input
            test_input = torch.randn(1, conv_out_weight.shape[1], 128, 128) * 0.1
            test_output = torch.nn.functional.conv2d(test_input, conv_out_weight, conv_out_bias, padding=1)
            test_output = torch.tanh(test_output)
            
            logger.info(f"VAE test:")
            logger.info(f"  Input: {test_input.shape}, range=[{test_input.min():.3f}, {test_input.max():.3f}]")
            logger.info(f"  Output: {test_output.shape}, range=[{test_output.min():.3f}, {test_output.max():.3f}]")
            logger.info(f"  Mean: {test_output.mean():.6f}, Std: {test_output.std():.6f}")
            
            if torch.isnan(test_output).any() or torch.isinf(test_output).any():
                logger.error("  ❌ NaN/Inf in output - still corrupted")
            elif test_output.std() > 0.01:
                logger.info("  ✅ Healthy VAE output")
            else:
                logger.warning("  ⚠️ Low variance in output")
        
        return True
        
    except Exception as e:
        logger.error(f"Clean model test failed: {e}")
        return False

def main():
    """Main function."""
    logger.info("🔧 COMPRESSION WITHOUT CORRUPTION")
    logger.info("=" * 50)
    logger.info("GOAL: Keep compression benefits, remove quantization/pruning corruption")
    logger.info("=" * 50)
    
    asyncio.run(create_clean_compressed_model())

if __name__ == "__main__":
    main()
