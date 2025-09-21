#!/usr/bin/env python3
"""
Test V-pred Integration
======================

Test script to verify V-pred diffusion model integration with DreamVisor.safetensors
"""

import asyncio
import json
import logging
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

try:
    from production_pipeline import ProductionDiffusionPipeline, list_available_models
except ImportError as e:
    print(f"❌ Failed to import production pipeline: {e}")
    sys.exit(1)

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def test_vpred_integration():
    """Test V-pred model integration"""
    
    print("🧪 Testing V-pred Integration")
    print("=" * 50)
    
    # Test 1: List available models
    print("\n📋 Test 1: List Available Models")
    models_info = list_available_models()
    print(f"Total models found: {models_info['model_count']}")
    print(f"Architectures: {models_info['architectures']}")
    
    vpred_models = [name for name, info in models_info['available_models'].items() 
                   if info.get('architecture') == 'vpred']
    
    if vpred_models:
        print(f"✅ V-pred models found: {vpred_models}")
        for model_name in vpred_models:
            model_info = models_info['available_models'][model_name]
            print(f"   - {model_name}: {model_info['size_gb']:.2f} GB")
            print(f"     Recommended CFG: {model_info['recommended_cfg']}")
            print(f"     Recommended Steps: {model_info['recommended_steps']}")
            print(f"     Default Prompts: {model_info.get('default_prompts', 'None')}")
    else:
        print("⚠️  No V-pred models found")
        print("   Make sure DreamVisor.safetensors is in model/VPRED/ directory")
        return False
    
    # Test 2: Initialize pipeline
    print("\n🚀 Test 2: Initialize Pipeline")
    try:
        pipeline = ProductionDiffusionPipeline()
        print("✅ Pipeline initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize pipeline: {e}")
        return False
    
    # Test 3: Load V-pred model
    print("\n📦 Test 3: Load V-pred Model")
    try:
        model_name = vpred_models[0]  # Use first V-pred model
        print(f"Loading model: {model_name}")
        
        load_result = await pipeline.load_model(model_name)
        print(f"✅ Model loaded successfully")
        print(f"   Loading time: {load_result.get('loading_time', 0):.3f}s")
        print(f"   Memory usage: {load_result.get('memory_usage_mb', 0):.2f}MB")
        print(f"   Architecture: {load_result.get('architecture', 'unknown')}")
        
    except Exception as e:
        print(f"❌ Failed to load V-pred model: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 4: Generate image with V-pred defaults
    print("\n🎨 Test 4: Generate Image with V-pred Defaults")
    try:
        # Use recommended V-pred settings
        result = await pipeline.generate_image(
            prompt="",  # Empty prompt to trigger defaults
            negative_prompt="",  # Empty negative prompt to trigger defaults
            width=512,
            height=512,
            num_inference_steps=30,  # V-pred recommended
            guidance_scale=6.0,      # V-pred recommended
            scheduler="Euler a",     # V-pred recommended
            model_name=model_name,
            enable_waifu2x=False,    # Disable for faster testing
            enable_adetailer=False   # Disable for faster testing
        )
        
        print("✅ Image generation completed successfully")
        print(f"   Inference time: {result['inference_time']:.3f}s")
        print(f"   Total time: {result['total_time']:.3f}s")
        print(f"   Seed used: {result['seed_used']}")
        
        # Save test image
        output_path = Path("test_outputs") / f"vpred_test_{model_name}.png"
        output_path.parent.mkdir(exist_ok=True)
        result['image'].save(output_path)
        print(f"   Image saved: {output_path}")
        
        # Verify parameters were applied correctly
        params = result['parameters']
        print(f"   Applied parameters:")
        print(f"     Steps: {params['steps']}")
        print(f"     CFG: {params['guidance_scale']}")
        print(f"     Scheduler: {params['scheduler']}")
        print(f"     Prompt: {params['prompt'][:50]}...")
        print(f"     Negative: {params['negative_prompt'][:50]}...")
        
    except Exception as e:
        print(f"❌ Failed to generate image: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test 5: Test with custom prompts
    print("\n🎯 Test 5: Generate with Custom Prompts")
    try:
        result = await pipeline.generate_image(
            prompt="beautiful anime girl, masterpiece, best quality, high resolution",
            negative_prompt="low quality, blurry, bad anatomy",
            width=768,
            height=768,
            num_inference_steps=30,
            guidance_scale=5.5,
            scheduler="Euler a",
            model_name=model_name,
            enable_waifu2x=False,
            enable_adetailer=False
        )
        
        print("✅ Custom prompt generation completed")
        print(f"   Inference time: {result['inference_time']:.3f}s")
        
        # Save test image
        output_path = Path("test_outputs") / f"vpred_custom_{model_name}.png"
        result['image'].save(output_path)
        print(f"   Image saved: {output_path}")
        
    except Exception as e:
        print(f"❌ Failed custom prompt generation: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Cleanup
    print("\n🧹 Cleanup")
    pipeline.cleanup()
    print("✅ Pipeline cleaned up successfully")
    
    print("\n🎉 All V-pred integration tests passed!")
    return True


async def main():
    """Main test function"""
    try:
        success = await test_vpred_integration()
        if success:
            print("\n✅ V-pred integration test completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ V-pred integration test failed!")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test crashed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
