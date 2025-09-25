#!/usr/bin/env python3
"""
Test script for DreamBeesArt FastAPI Backend
=========================================

This script tests the FastAPI backend functionality without requiring
the server to be running. It tests the core pipeline functionality
that the API depends on.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add the backend src directory to Python path
backend_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(backend_src))

from production_pipeline import ProductionDiffusionPipeline, list_available_models

async def test_pipeline_initialization():
    """Test pipeline initialization."""
    print("🧪 Testing pipeline initialization...")
    
    try:
        pipeline = ProductionDiffusionPipeline(enable_waifu2x=True)
        print("✅ Pipeline initialized successfully")
        
        # Test model discovery
        models = pipeline.get_available_models()
        print(f"✅ Found {len(models)} available models: {models}")
        
        # Test fallback model
        fallback = pipeline.get_fallback_model()
        if fallback:
            print(f"✅ Fallback model: {fallback}")
        else:
            print("⚠️  No fallback model found")
        
        return pipeline
        
    except Exception as e:
        print(f"❌ Pipeline initialization failed: {e}")
        return None

async def test_model_loading(pipeline):
    """Test model loading."""
    print("\n🧪 Testing model loading...")
    
    try:
        # Get available models
        models = pipeline.get_available_models()
        if not models:
            print("⚠️  No models available for testing")
            return False
        
        # Try to load the first available model
        model_name = models[0]
        print(f"🔄 Loading model: {model_name}")
        
        result = await pipeline.load_model(model_name)
        print(f"✅ Model loading result: {result['status']}")
        
        if result['status'] == 'loaded':
            print(f"⏱️  Loading time: {result['loading_time']:.2f}s")
            print(f"💾 Memory usage: {result['memory_usage_mb']:.2f}MB")
            return True
        else:
            print(f"⚠️  Model loading status: {result['status']}")
            return False
            
    except Exception as e:
        print(f"❌ Model loading test failed: {e}")
        return False

async def test_image_generation(pipeline):
    """Test image generation."""
    print("\n🧪 Testing image generation...")
    
    try:
        if not pipeline.is_loaded:
            print("⚠️  No model loaded, skipping generation test")
            return False
        
        # Generate a simple test image
        result = await pipeline.generate_image(
            prompt="a simple test image, a red circle on white background",
            width=256,
            height=256,
            num_inference_steps=10,
            guidance_scale=7.0,
            seed=42,
            enable_waifu2x=False  # Disable for faster testing
        )
        
        print(f"✅ Image generation completed!")
        print(f"⏱️  Generation time: {result['total_time']:.2f}s")
        print(f"🎲 Seed used: {result['seed_used']}")
        print(f"📐 Dimensions: {result['actual_dimensions']}")
        
        # Check if image was generated
        if result['image']:
            print(f"✅ Image generated successfully")
            return True
        else:
            print(f"❌ No image in result")
            return False
            
    except Exception as e:
        print(f"❌ Image generation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_model_switching(pipeline):
    """Test model switching."""
    print("\n🧪 Testing model switching...")
    
    try:
        models = pipeline.get_available_models()
        if len(models) < 2:
            print("⚠️  Need at least 2 models to test switching")
            return True  # Not a failure, just can't test
        
        # Switch to a different model
        target_model = models[1] if len(models) > 1 else models[0]
        print(f"🔄 Switching to model: {target_model}")
        
        result = pipeline.switch_model(target_model)
        print(f"✅ Model switch result: {result['status']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model switching test failed: {e}")
        return False

async def test_waifu2x_functionality(pipeline):
    """Test waifu2x functionality."""
    print("\n🧪 Testing waifu2x functionality...")
    
    try:
        if not pipeline.enable_waifu2x:
            print("⚠️  Waifu2x not enabled, skipping test")
            return True
        
        if not pipeline.waifu2x_processor:
            print("⚠️  Waifu2x processor not available, skipping test")
            return True
        
        print(f"✅ Waifu2x processor type: {pipeline.waifu2x_processor_type}")
        return True
        
    except Exception as e:
        print(f"❌ Waifu2x test failed: {e}")
        return False

async def test_list_models_function():
    """Test the list_models function."""
    print("\n🧪 Testing list_models function...")
    
    try:
        models_info = list_available_models()
        print(f"✅ Found {models_info['model_count']} models")
        print(f"📦 Architectures: {models_info['architectures']}")
        
        for model_name, model_info in models_info['available_models'].items():
            print(f"   - {model_name}: {model_info['architecture']} ({model_info['size_gb']:.2f}GB)")
        
        return True
        
    except Exception as e:
        print(f"❌ list_models test failed: {e}")
        return False

async def test_cleanup(pipeline):
    """Test cleanup functionality."""
    print("\n🧪 Testing cleanup...")
    
    try:
        pipeline.cleanup()
        print("✅ Cleanup completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Cleanup test failed: {e}")
        return False

async def main():
    """Run all tests."""
    print("🧪 DreamBeesArt FastAPI Backend - Test Suite")
    print("=" * 50)
    
    tests_passed = 0
    tests_total = 0
    
    # Test 1: Pipeline initialization
    tests_total += 1
    pipeline = await test_pipeline_initialization()
    if pipeline:
        tests_passed += 1
    
    # Test 2: List models function
    tests_total += 1
    if await test_list_models_function():
        tests_passed += 1
    
    # Test 3: Model loading (only if pipeline was created)
    if pipeline:
        tests_total += 1
        if await test_model_loading(pipeline):
            tests_passed += 1
        
        # Test 4: Image generation (only if model was loaded)
        if pipeline.is_loaded:
            tests_total += 1
            if await test_image_generation(pipeline):
                tests_passed += 1
        
        # Test 5: Model switching
        tests_total += 1
        if await test_model_switching(pipeline):
            tests_passed += 1
        
        # Test 6: Waifu2x functionality
        tests_total += 1
        if await test_waifu2x_functionality(pipeline):
            tests_passed += 1
        
        # Test 7: Cleanup
        tests_total += 1
        if await test_cleanup(pipeline):
            tests_passed += 1
    
    # Print results
    print("\n" + "=" * 50)
    print(f"🧪 Test Results: {tests_passed}/{tests_total} tests passed")
    
    if tests_passed == tests_total:
        print("✅ All tests passed! The FastAPI backend should work correctly.")
        return 0
    else:
        print(f"❌ {tests_total - tests_passed} tests failed. Check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
