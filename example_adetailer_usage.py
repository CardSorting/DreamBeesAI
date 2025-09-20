#!/usr/bin/env python3
"""
ADetailer Integration Usage Example
==================================

This script demonstrates how to use the ADetailer integration in the production pipeline.
"""

import asyncio
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from production_pipeline import ProductionDiffusionPipeline

async def example_basic_adetailer():
    """Basic example of using ADetailer with the production pipeline."""
    print("🎯 Basic ADetailer Example")
    print("="*50)
    
    # Initialize pipeline with ADetailer enabled
    pipeline = ProductionDiffusionPipeline(
        device="cuda",  # or "cpu"
        enable_adetailer=True,
        enable_waifu2x=False  # Disable waifu2x to focus on ADetailer
    )
    
    try:
        # Load a model (will use first available if not specified)
        await pipeline.load_model()
        
        # Generate image with ADetailer face enhancement
        result = await pipeline.generate_image(
            prompt="portrait of a beautiful anime girl, detailed face, high quality, masterpiece",
            negative_prompt="blurry, low quality, distorted face, bad anatomy",
            width=512,
            height=512,
            num_inference_steps=28,
            guidance_scale=7.0,
            seed=42,
            
            # ADetailer settings
            enable_adetailer=True,
            adetailer_detection_model="face",  # Options: face, person, hand, mediapipe_face
            adetailer_confidence=0.3,          # Detection confidence (0.0-1.0)
            adetailer_inpaint_strength=0.4,    # Inpainting strength (0.0-1.0)
            adetailer_inpaint_steps=20,        # Inpainting steps
            adetailer_inpaint_cfg=7.0,         # Inpainting CFG scale
            
            # Optional: specific prompt for face enhancement
            adetailer_face_prompt="beautiful detailed face, perfect eyes, smooth skin",
            adetailer_face_negative_prompt="blurry face, distorted features, bad eyes"
        )
        
        # Save the result
        output_path = Path("example_adetailer_output.png")
        result["image"].save(output_path)
        
        # Print results
        print(f"✅ Image generated and saved to: {output_path}")
        print(f"⏱️  Total time: {result['total_time']:.3f}s")
        print(f"🎯 ADetailer time: {result['adetailer_time']:.3f}s")
        
        # ADetailer results
        adetailer_info = result.get("adetailer_enhancement", {})
        if adetailer_info:
            faces_detected = adetailer_info.get("faces_detected", 0)
            faces_enhanced = adetailer_info.get("faces_enhanced", 0)
            print(f"🎭 Faces detected: {faces_detected}")
            print(f"✨ Faces enhanced: {faces_enhanced}")
            
            if adetailer_info.get("enhancement_applied", False):
                print("🎉 ADetailer enhancement successfully applied!")
            else:
                print("⚠️  ADetailer enhancement was not applied")
        
    finally:
        # Always cleanup
        pipeline.cleanup()

async def example_advanced_adetailer():
    """Advanced example with different detection models and settings."""
    print("\n🔬 Advanced ADetailer Example")
    print("="*50)
    
    pipeline = ProductionDiffusionPipeline(
        device="cuda",
        enable_adetailer=True,
        enable_waifu2x=True  # Enable both ADetailer and waifu2x
    )
    
    try:
        await pipeline.load_model()
        
        # Test different detection models
        detection_models = ["face", "mediapipe_face"]  # You can add more: person, hand
        
        for i, model in enumerate(detection_models):
            print(f"\n🎯 Testing detection model: {model}")
            
            result = await pipeline.generate_image(
                prompt="portrait of a young woman with detailed facial features",
                negative_prompt="blurry, distorted, low quality",
                width=512,
                height=512,
                seed=100 + i,  # Different seed for each test
                
                # ADetailer settings
                enable_adetailer=True,
                adetailer_detection_model=model,
                adetailer_confidence=0.25,  # Lower confidence for more detections
                adetailer_mask_dilation=6,   # Larger mask dilation
                adetailer_mask_blur=6,       # More mask blur
                adetailer_mask_padding=40,   # More padding
                adetailer_inpaint_strength=0.35,  # Slightly lower strength
                adetailer_inpaint_steps=25,        # More steps for better quality
                
                # Waifu2x settings (applied after ADetailer)
                enable_waifu2x=True,
                waifu2x_scale=2.0,
                waifu2x_noise_level=1
            )
            
            # Save result
            output_path = Path(f"example_advanced_{model}.png")
            result["image"].save(output_path)
            
            # Print results
            adetailer_info = result.get("adetailer_enhancement", {})
            waifu2x_info = result.get("waifu2x_enhancement", {})
            
            print(f"   💾 Saved to: {output_path}")
            print(f"   🎭 Faces detected: {adetailer_info.get('faces_detected', 0)}")
            print(f"   ✨ Faces enhanced: {adetailer_info.get('faces_enhanced', 0)}")
            print(f"   🎯 ADetailer applied: {adetailer_info.get('enhancement_applied', False)}")
            print(f"   ✨ Waifu2x applied: {waifu2x_info.get('enhancement_applied', False)}")
            
    finally:
        pipeline.cleanup()

async def example_cli_equivalent():
    """Show how to achieve the same result using CLI."""
    print("\n💻 CLI Equivalent Commands")
    print("="*50)
    
    print("Basic ADetailer usage:")
    print("python production_pipeline.py \\")
    print("  --prompt 'portrait of a beautiful anime girl, detailed face' \\")
    print("  --negative-prompt 'blurry, low quality, distorted face' \\")
    print("  --output 'output_with_adetailer.png' \\")
    print("  --enable-adetailer \\")
    print("  --adetailer-model face \\")
    print("  --adetailer-confidence 0.3 \\")
    print("  --adetailer-strength 0.4")
    
    print("\nAdvanced ADetailer with custom face prompt:")
    print("python production_pipeline.py \\")
    print("  --prompt 'portrait of a young woman' \\")
    print("  --output 'output_advanced_adetailer.png' \\")
    print("  --enable-adetailer \\")
    print("  --adetailer-model mediapipe_face \\")
    print("  --adetailer-confidence 0.25 \\")
    print("  --adetailer-mask-dilation 6 \\")
    print("  --adetailer-strength 0.35 \\")
    print("  --adetailer-steps 25 \\")
    print("  --adetailer-face-prompt 'beautiful detailed face, perfect eyes' \\")
    print("  --enable-waifu2x")
    
    print("\nDisable ADetailer:")
    print("python production_pipeline.py \\")
    print("  --prompt 'your prompt here' \\")
    print("  --output 'output_no_adetailer.png' \\")
    print("  --disable-adetailer")

async def main():
    """Run all examples."""
    print("🚀 ADetailer Integration Examples")
    print("="*60)
    
    try:
        # Run basic example
        await example_basic_adetailer()
        
        # Run advanced example
        await example_advanced_adetailer()
        
        # Show CLI examples
        await example_cli_equivalent()
        
        print("\n🎉 All examples completed!")
        print("\nKey ADetailer Parameters:")
        print("- detection_model: 'face', 'person', 'hand', 'mediapipe_face'")
        print("- confidence: 0.0-1.0 (lower = more detections)")
        print("- inpaint_strength: 0.0-1.0 (higher = more changes)")
        print("- inpaint_steps: 15-30 (more = better quality)")
        print("- mask_dilation/blur/padding: adjust detection area")
        print("- face_prompt: specific prompt for face enhancement")
        
    except Exception as e:
        print(f"❌ Example failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
