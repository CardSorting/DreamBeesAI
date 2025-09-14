#!/usr/bin/env python3
"""
Quick Fix for Model Size Issue
=============================

This script implements a simple but effective fix for the model size issue by:
1. Using more aggressive pruning (higher sparsity)
2. Using INT8 quantization more effectively
3. Saving in a more compressed format
"""

import asyncio
import torch
import logging
from pathlib import Path
from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def fix_size_issue():
    """Fix the model size issue with more aggressive settings."""
    
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    
    # Create pipeline configuration with more aggressive settings
    config = PipelineConfig(
        chunk_size_mb=100,  # Larger chunks for efficiency
        max_concurrent_chunks=2,
        num_pruning_workers=1,
        num_quantization_workers=1,
        pruning_sparsity=0.30,  # 30% sparsity for more aggressive pruning
        quantization_method="int8",  # Use INT8 for actual size reduction
        output_dir="./fixed_output",
        save_final_model=True,
        save_intermediate=False  # Don't save intermediate files
    )
    
    # Create pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        logger.info("🚀 Starting aggressive model optimization...")
        
        # Process model
        stats = await pipeline.process_model()
        
        # Analyze results
        logger.info("📊 Processing Results:")
        logger.info(f"   Total chunks: {stats.total_chunks}")
        logger.info(f"   Processed chunks: {stats.processed_chunks}")
        logger.info(f"   Failed chunks: {stats.failed_chunks}")
        logger.info(f"   Parameters pruned: {stats.parameters_pruned:,}")
        logger.info(f"   Memory saved: {stats.memory_saved_mb:.2f}MB")
        
        # Check file sizes
        output_dir = Path(config.output_dir)
        final_model_path = output_dir / "processed_model.pt"
        
        if final_model_path.exists():
            original_size = Path(model_path).stat().st_size / (1024 * 1024)
            processed_size = final_model_path.stat().st_size / (1024 * 1024)
            size_reduction = (original_size - processed_size) / original_size * 100
            
            logger.info(f"📁 File Size Analysis:")
            logger.info(f"   Original model: {original_size:.2f}MB")
            logger.info(f"   Processed model: {processed_size:.2f}MB")
            logger.info(f"   Size reduction: {size_reduction:.1f}%")
            
            if size_reduction > 10:  # At least 10% reduction
                logger.info("✅ SUCCESS: Significant size reduction achieved!")
            else:
                logger.warning("⚠️  WARNING: Size reduction is still minimal")
                
                # Try additional compression
                await additional_compression(final_model_path)
        else:
            logger.error("❌ FAILED: Processed model file not found")
            
    except Exception as e:
        logger.error(f"❌ Processing failed: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise


async def additional_compression(model_path: Path):
    """Apply additional compression to the model."""
    logger.info("🔧 Applying additional compression...")
    
    try:
        # Load the model
        model_data = torch.load(str(model_path), map_location='cpu')
        tensors = model_data.get('tensors', {})
        
        # Apply additional INT8 quantization to remaining tensors
        compressed_tensors = {}
        total_original_size = 0
        total_compressed_size = 0
        
        for key, tensor in tensors.items():
            if isinstance(tensor, torch.Tensor):
                original_size = tensor.numel() * tensor.element_size()
                total_original_size += original_size
                
                # Skip if already quantized
                if tensor.dtype == torch.uint8:
                    compressed_tensors[key] = tensor
                    total_compressed_size += tensor.numel() * 1
                else:
                    # Apply INT8 quantization
                    zeros = (tensor == 0).sum().item()
                    if zeros > 0:
                        # Preserve zeros
                        zero_mask = (tensor == 0)
                        scale = tensor.abs().max() / 127.0
                        quantized = (tensor / scale).round().clamp(0, 255).to(torch.uint8)
                        quantized[zero_mask] = 0
                        compressed_tensors[key] = quantized
                        total_compressed_size += tensor.numel() * 1
                    else:
                        # No zeros, just quantize
                        scale = tensor.abs().max() / 127.0
                        quantized = (tensor / scale).round().clamp(0, 255).to(torch.uint8)
                        compressed_tensors[key] = quantized
                        total_compressed_size += tensor.numel() * 1
            else:
                compressed_tensors[key] = tensor
        
        # Save compressed model
        compressed_data = {
            'tensors': compressed_tensors,
            'metadata': model_data.get('metadata', {})
        }
        
        compressed_path = model_path.parent / "processed_model_compressed.pt"
        torch.save(compressed_data, str(compressed_path))
        
        # Get file sizes
        original_size = model_path.stat().st_size / (1024 * 1024)
        compressed_size = compressed_path.stat().st_size / (1024 * 1024)
        compression_ratio = original_size / compressed_size
        
        logger.info(f"📦 Additional Compression Results:")
        logger.info(f"   Original processed: {original_size:.1f}MB")
        logger.info(f"   Compressed: {compressed_size:.1f}MB")
        logger.info(f"   Compression ratio: {compression_ratio:.2f}x")
        
        # Compare with original model
        original_model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
        original_model_size = Path(original_model_path).stat().st_size / (1024 * 1024)
        total_reduction = (original_model_size - compressed_size) / original_model_size * 100
        
        logger.info(f"🎯 Total Size Reduction:")
        logger.info(f"   Original model: {original_model_size:.1f}MB")
        logger.info(f"   Final compressed: {compressed_size:.1f}MB")
        logger.info(f"   Total reduction: {total_reduction:.1f}%")
        
        if total_reduction > 15:  # At least 15% reduction
            logger.info("✅ SUCCESS: Significant total size reduction achieved!")
        else:
            logger.warning("⚠️  WARNING: Total size reduction is still minimal")
        
    except Exception as e:
        logger.error(f"Additional compression failed: {e}")


async def main():
    """Main function."""
    logger.info("🔧 Starting Model Size Fix")
    logger.info("=" * 50)
    
    await fix_size_issue()
    
    logger.info("=" * 50)
    logger.info("🏁 Size fix completed!")


if __name__ == "__main__":
    asyncio.run(main())
