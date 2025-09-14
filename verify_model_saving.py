#!/usr/bin/env python3
"""
Verify Model Saving
==================

Simple script to verify that the model saving functionality works correctly.
"""

import asyncio
import torch
import tempfile
import shutil
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_model_saving():
    """Test the model saving functionality."""
    logger.info("Testing model saving functionality...")
    
    # Create a dummy model for testing
    dummy_tensors = {
        'conditioner.embedders.0.weight': torch.randn(100, 100),
        'conditioner.embedders.0.bias': torch.randn(100),
        'model.diffusion_model.layer1.weight': torch.randn(200, 200),
        'model.diffusion_model.layer1.bias': torch.randn(200),
        'first_stage_model.encoder.weight': torch.randn(50, 50),
        'first_stage_model.encoder.bias': torch.randn(50),
    }
    
    # Create temporary directory for testing
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Create a dummy model file
        model_path = temp_path / "test_model.safetensors"
        from safetensors.torch import save_file
        save_file(dummy_tensors, str(model_path))
        
        logger.info(f"Created test model: {model_path}")
        logger.info(f"Model contains {len(dummy_tensors)} tensors")
        
        # Test the streaming pipeline
        from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig
        
        # Create pipeline configuration
        config = PipelineConfig(
            chunk_size_mb=1,  # Small chunks for testing
            max_concurrent_chunks=2,
            num_pruning_workers=1,
            num_quantization_workers=1,
            num_validation_workers=1,
            num_saving_workers=1,
            enable_pruning=True,
            enable_quantization=True,
            enable_validation=True,
            enable_saving=True,
            pruning_sparsity=0.1,
            quantization_method="int8",
            output_dir=str(temp_path / "output"),
            save_intermediate=True,
            save_final_model=True,
            max_processing_time=60.0,  # 1 minute timeout for testing
            progress_report_interval=5.0
        )
        
        # Create and run pipeline
        pipeline = AsyncStreamingPipeline(str(model_path), config)
        
        try:
            logger.info("Starting pipeline processing...")
            stats = await pipeline.process_model()
            
            logger.info("Pipeline processing completed!")
            logger.info(f"Processed chunks: {stats.processed_chunks}/{stats.total_chunks}")
            
            # Check output directory
            output_dir = temp_path / "output"
            if output_dir.exists():
                files = list(output_dir.glob("*"))
                logger.info(f"Output directory contains {len(files)} files:")
                
                for file in files:
                    size_mb = file.stat().st_size / (1024 * 1024)
                    logger.info(f"  - {file.name} ({size_mb:.2f}MB)")
                
                # Check for final model
                final_model = output_dir / "processed_model.safetensors"
                if final_model.exists():
                    logger.info(f"✅ Final model saved successfully: {final_model}")
                    
                    # Verify the saved model can be loaded
                    try:
                        loaded_tensors = {}
                        from safetensors import safe_open
                        with safe_open(str(final_model), framework="pt", device="cpu") as f:
                            for key in f.keys():
                                loaded_tensors[key] = f.get_tensor(key)
                        
                        logger.info(f"✅ Final model loaded successfully with {len(loaded_tensors)} tensors")
                        
                        # Check if tensors were processed (pruned/quantized)
                        original_total_params = sum(tensor.numel() for tensor in dummy_tensors.values())
                        processed_total_params = sum(tensor.numel() for tensor in loaded_tensors.values())
                        
                        logger.info(f"Original model: {original_total_params:,} parameters")
                        logger.info(f"Processed model: {processed_total_params:,} parameters")
                        
                        if processed_total_params < original_total_params:
                            logger.info("✅ Model was successfully pruned!")
                        else:
                            logger.info("ℹ️  Model parameters unchanged (may be due to small test size)")
                        
                    except Exception as e:
                        logger.error(f"❌ Failed to load final model: {e}")
                        return False
                else:
                    logger.error("❌ Final model not found!")
                    return False
                
                # Check for metadata
                metadata_file = output_dir / "model_metadata.json"
                if metadata_file.exists():
                    logger.info(f"✅ Metadata file saved: {metadata_file}")
                else:
                    logger.warning("⚠️  Metadata file not found")
                
                # Check for processing report
                report_file = output_dir / "processing_report.json"
                if report_file.exists():
                    logger.info(f"✅ Processing report saved: {report_file}")
                else:
                    logger.warning("⚠️  Processing report not found")
                
                return True
            else:
                logger.error("❌ Output directory not created!")
                return False
                
        except Exception as e:
            logger.error(f"❌ Pipeline processing failed: {e}")
            return False


async def main():
    """Main function."""
    logger.info("🧪 Testing model saving functionality...")
    
    try:
        success = await test_model_saving()
        
        if success:
            logger.info("🎉 All tests passed! Model saving works correctly.")
            return 0
        else:
            logger.error("❌ Tests failed! Model saving has issues.")
            return 1
            
    except Exception as e:
        logger.error(f"❌ Test failed with exception: {e}")
        return 1


if __name__ == "__main__":
    import sys
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
