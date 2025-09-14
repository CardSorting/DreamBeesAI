#!/usr/bin/env python3
"""
Run Async Streaming System
=========================

Simple script to run the async streaming system with the SDXL model.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from async_streaming_pipeline import AsyncStreamingPipeline, PipelineConfig


async def main():
    """Main function to run the async streaming system."""
    
    # Default model path
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    
    # Check if model exists
    if not Path(model_path).exists():
        print(f"❌ Model file not found: {model_path}")
        print("Please ensure the SDXL model file exists at the specified path.")
        return 1
    
    # Create output directory
    output_dir = "./output"
    Path(output_dir).mkdir(exist_ok=True)
    
    print("🚀 Starting Async Streaming System for SDXL Model Processing")
    print(f"📁 Model: {model_path}")
    print(f"📁 Output: {output_dir}")
    print()
    
    # Create pipeline configuration
    config = PipelineConfig(
        # Model streaming
        chunk_size_mb=100,
        max_concurrent_chunks=3,
        prefetch_chunks=2,
        memory_limit_gb=8.0,
        
        # Worker configuration
        num_pruning_workers=2,
        num_quantization_workers=1,
        num_validation_workers=1,
        num_saving_workers=1,
        
        # Processing configuration
        enable_pruning=True,
        enable_quantization=True,
        enable_validation=True,
        enable_saving=True,
        
        # Pruning configuration
        pruning_sparsity=0.15,
        pruning_method="magnitude",
        preserve_attention=True,
        preserve_embeddings=True,
        
        # Quantization configuration
        quantization_method="int8",
        per_channel_quantization=True,
        symmetric_quantization=True,
        
        # Output configuration
        output_dir=output_dir,
        save_intermediate=True,
        save_final_model=True,
        
        # Performance configuration
        max_processing_time=3600.0,  # 1 hour
        progress_report_interval=30.0  # 30 seconds
    )
    
    # Create and run pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        print("⚙️  Initializing pipeline...")
        await pipeline.initialize()
        
        print("🔄 Processing model...")
        stats = await pipeline.process_model()
        
        print()
        print("✅ Processing completed successfully!")
        print("📊 Results:")
        print(f"   • Chunks processed: {stats.processed_chunks}/{stats.total_chunks}")
        print(f"   • Success rate: {stats.processed_chunks/max(stats.total_chunks, 1)*100:.1f}%")
        print(f"   • Parameters pruned: {stats.parameters_pruned:,}")
        print(f"   • Parameters quantized: {stats.parameters_quantized:,}")
        print(f"   • Memory saved: {stats.memory_saved_mb:.2f}MB")
        print(f"   • Compression ratio: {stats.compression_ratio:.2f}x")
        
        if stats.end_time and stats.start_time:
            total_time = stats.end_time - stats.start_time
            print(f"   • Total time: {total_time:.2f} seconds")
        
        print()
        print(f"📁 Output files saved to: {output_dir}")
        
        # List output files
        output_path = Path(output_dir)
        if output_path.exists():
            files = list(output_path.glob("*"))
            if files:
                print("📄 Generated files:")
                for file in files:
                    size_mb = file.stat().st_size / (1024 * 1024)
                    if file.name == "processed_model.safetensors":
                        print(f"   • {file.name} ({size_mb:.2f}MB) - 🎯 FINAL PROCESSED MODEL")
                    elif file.name.endswith(".safetensors"):
                        print(f"   • {file.name} ({size_mb:.2f}MB) - Intermediate chunk")
                    elif file.name.endswith(".json"):
                        print(f"   • {file.name} ({size_mb:.2f}MB) - Metadata/Report")
                    else:
                        print(f"   • {file.name} ({size_mb:.2f}MB)")
                
                # Check if final model exists
                final_model = output_path / "processed_model.safetensors"
                if final_model.exists():
                    print(f"\n🎉 SUCCESS: Final processed model saved to:")
                    print(f"   📁 {final_model.absolute()}")
                    print(f"   📊 Size: {final_model.stat().st_size / (1024*1024):.2f}MB")
                else:
                    print("\n⚠️  WARNING: Final processed model not found!")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n🛑 Processing interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Processing failed: {e}")
        return 1


if __name__ == "__main__":
    # Check if required dependencies are available
    try:
        import torch
        import safetensors
        import asyncio
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install required dependencies:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    # Run the main function
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
