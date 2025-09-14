#!/usr/bin/env python3
"""
Test script to validate tensor preservation fix
==============================================

This script tests the fixed pipeline to ensure that:
1. Pruning actually modifies tensors (creates zeros)
2. Quantization preserves the pruned zeros
3. Final model contains the expected sparsity
4. Model size is actually reduced
"""

import asyncio
import torch
import logging
from pathlib import Path
import json
from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig
from async_pruning_worker import PruningConfig

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_tensor_preservation():
    """Test that tensor modifications are preserved through the pipeline."""
    
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    
    # Create pipeline configuration with aggressive pruning for testing
    config = PipelineConfig(
        chunk_size_mb=50,  # Smaller chunks for better testing
        max_concurrent_chunks=2,
        num_pruning_workers=1,
        num_quantization_workers=1,
        pruning_sparsity=0.20,  # 20% sparsity for clear results
        quantization_method="int8",  # Use INT8 for actual size reduction
        output_dir="./test_output",
        save_final_model=True,
        save_intermediate=True
    )
    
    # Create pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        logger.info("🚀 Starting tensor preservation test...")
        
        # Process model
        stats = await pipeline.process_model()
        
        # Analyze results
        logger.info("📊 Processing Results:")
        logger.info(f"   Total chunks: {stats.total_chunks}")
        logger.info(f"   Processed chunks: {stats.processed_chunks}")
        logger.info(f"   Failed chunks: {stats.failed_chunks}")
        logger.info(f"   Parameters pruned: {stats.parameters_pruned:,}")
        logger.info(f"   Memory saved: {stats.memory_saved_mb:.2f}MB")
        logger.info(f"   Compression ratio: {stats.compression_ratio:.2f}x")
        
        # Check if output files exist
        output_dir = Path(config.output_dir)
        final_model_path = output_dir / "processed_model.pt"
        metadata_path = output_dir / "model_metadata.json"
        
        if final_model_path.exists():
            # Get file sizes
            original_size = Path(model_path).stat().st_size / (1024 * 1024)
            processed_size = final_model_path.stat().st_size / (1024 * 1024)
            size_reduction = (original_size - processed_size) / original_size * 100
            
            logger.info(f"📁 File Size Analysis:")
            logger.info(f"   Original model: {original_size:.2f}MB")
            logger.info(f"   Processed model: {processed_size:.2f}MB")
            logger.info(f"   Size reduction: {size_reduction:.1f}%")
            
            # Load and analyze the processed model
            await analyze_processed_model(final_model_path)
            
            # Check if size reduction is significant
            if size_reduction > 5:  # At least 5% reduction
                logger.info("✅ SUCCESS: Model size was reduced significantly!")
            else:
                logger.warning("⚠️  WARNING: Model size reduction is minimal")
                
        else:
            logger.error("❌ FAILED: Processed model file not found")
            
        # Check metadata
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            
            logger.info(f"📄 Metadata Analysis:")
            logger.info(f"   Total tensors: {metadata.get('total_tensors', 'N/A')}")
            logger.info(f"   File size: {metadata.get('file_size_mb', 'N/A'):.2f}MB")
            
            processing_stats = metadata.get('processing_stats', {})
            logger.info(f"   Parameters pruned: {processing_stats.get('parameters_pruned', 0):,}")
            logger.info(f"   Memory saved: {processing_stats.get('memory_saved_mb', 0):.2f}MB")
            
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        raise


async def analyze_processed_model(model_path: Path):
    """Analyze the processed model to verify sparsity."""
    try:
        import torch
        
        total_elements = 0
        total_zeros = 0
        tensor_analysis = {}
        
        logger.info("🔍 Analyzing processed model tensors...")
        
        # Load the model data
        model_data = torch.load(str(model_path), map_location='cpu')
        tensors = model_data.get('tensors', {})
        
        for key, tensor in tensors.items():
            if isinstance(tensor, torch.Tensor):
                # Handle sparse tensors
                if tensor.is_sparse:
                    elements = tensor.numel()
                    zeros = elements - tensor.values().numel()
                    sparsity = zeros / elements if elements > 0 else 0
                else:
                    elements = tensor.numel()
                    zeros = (tensor == 0).sum().item()
                    sparsity = zeros / elements if elements > 0 else 0
                
                total_elements += elements
                total_zeros += zeros
                
                # Store analysis for significant tensors
                if elements > 1000:  # Only analyze tensors with >1000 elements
                    tensor_analysis[key] = {
                        'elements': elements,
                        'zeros': zeros,
                        'sparsity': sparsity
                    }
        
        overall_sparsity = total_zeros / total_elements if total_elements > 0 else 0
        
        logger.info(f"📈 Sparsity Analysis:")
        logger.info(f"   Total elements: {total_elements:,}")
        logger.info(f"   Total zeros: {total_zeros:,}")
        logger.info(f"   Overall sparsity: {overall_sparsity:.2%}")
        
        # Find most sparse tensors
        sparse_tensors = sorted(
            tensor_analysis.items(), 
            key=lambda x: x[1]['sparsity'], 
            reverse=True
        )[:5]
        
        logger.info(f"🏆 Top 5 most sparse tensors:")
        for key, analysis in sparse_tensors:
            logger.info(f"   {key}: {analysis['sparsity']:.2%} sparsity "
                       f"({analysis['zeros']:,}/{analysis['elements']:,} zeros)")
        
        # Validate sparsity
        if overall_sparsity > 0.05:  # At least 5% sparsity
            logger.info("✅ SUCCESS: Model shows significant sparsity!")
        else:
            logger.warning("⚠️  WARNING: Model shows minimal sparsity")
            
        if total_zeros == 0:
            logger.error("❌ CRITICAL: No zeros found in processed model - pruning failed!")
            
    except Exception as e:
        logger.error(f"Failed to analyze processed model: {e}")


async def main():
    """Main test function."""
    logger.info("🧪 Starting Tensor Preservation Test")
    logger.info("=" * 50)
    
    await test_tensor_preservation()
    
    logger.info("=" * 50)
    logger.info("🏁 Test completed!")


if __name__ == "__main__":
    asyncio.run(main())
