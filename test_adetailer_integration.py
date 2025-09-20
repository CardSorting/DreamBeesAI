#!/usr/bin/env python3
"""
Test Script for ADetailer Integration
====================================

This script tests the ADetailer functionality integrated into the production pipeline.
It generates test images with faces and validates that ADetailer enhancement works properly.
"""

import asyncio
import sys
import logging
import time
from pathlib import Path
from PIL import Image

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from production_pipeline import ProductionDiffusionPipeline
    from adetailer_processor import ADetailerProcessor
except ImportError as e:
    print(f"❌ Failed to import required modules: {e}")
    print("Make sure you're running this from the dreamfast directory")
    sys.exit(1)

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ADetailerTester:
    """Test class for ADetailer integration."""
    
    def __init__(self):
        self.test_results = []
        self.output_dir = Path("test_outputs")
        self.output_dir.mkdir(exist_ok=True)
    
    async def test_adetailer_standalone(self):
        """Test ADetailer processor standalone functionality."""
        logger.info("🧪 Testing ADetailer processor standalone...")
        
        try:
            # Initialize processor
            processor = ADetailerProcessor()
            
            # Check if ADetailer is available
            if not processor.enable_inpainting:
                logger.warning("⚠️  ADetailer not available for testing")
                return {
                    "test": "adetailer_standalone",
                    "status": "skipped",
                    "reason": "adetailer_not_available"
                }
            
            # Get available models
            available_models = processor.get_available_models()
            logger.info(f"📦 Available detection models: {available_models}")
            
            # Cleanup
            processor.cleanup()
            
            return {
                "test": "adetailer_standalone",
                "status": "passed",
                "available_models": available_models
            }
            
        except Exception as e:
            logger.error(f"❌ ADetailer standalone test failed: {e}")
            return {
                "test": "adetailer_standalone",
                "status": "failed",
                "error": str(e)
            }
    
    async def test_pipeline_initialization(self):
        """Test pipeline initialization with ADetailer enabled."""
        logger.info("🧪 Testing pipeline initialization with ADetailer...")
        
        try:
            # Initialize pipeline with ADetailer enabled
            pipeline = ProductionDiffusionPipeline(
                device="cuda" if sys.platform != "darwin" else "cpu",
                enable_adetailer=True,
                enable_waifu2x=False  # Disable waifu2x to focus on ADetailer
            )
            
            # Check initialization status
            adetailer_enabled = pipeline.enable_adetailer
            adetailer_processor_available = pipeline.adetailer_processor is not None
            
            logger.info(f"🎯 ADetailer enabled: {adetailer_enabled}")
            logger.info(f"🎯 ADetailer processor available: {adetailer_processor_available}")
            
            # Cleanup
            pipeline.cleanup()
            
            return {
                "test": "pipeline_initialization",
                "status": "passed",
                "adetailer_enabled": adetailer_enabled,
                "adetailer_processor_available": adetailer_processor_available
            }
            
        except Exception as e:
            logger.error(f"❌ Pipeline initialization test failed: {e}")
            return {
                "test": "pipeline_initialization",
                "status": "failed",
                "error": str(e)
            }
    
    async def test_face_generation_with_adetailer(self):
        """Test generating an image with a face and applying ADetailer."""
        logger.info("🧪 Testing face generation with ADetailer enhancement...")
        
        try:
            # Initialize pipeline
            pipeline = ProductionDiffusionPipeline(
                device="cuda" if sys.platform != "darwin" else "cpu",
                enable_adetailer=True,
                enable_waifu2x=False
            )
            
            # Check if we have models available
            available_models = pipeline.get_available_models()
            if not available_models:
                logger.warning("⚠️  No models available for testing")
                return {
                    "test": "face_generation_with_adetailer",
                    "status": "skipped",
                    "reason": "no_models_available"
                }
            
            # Use first available model
            model_name = available_models[0]
            logger.info(f"🎯 Using model: {model_name}")
            
            # Load model
            await pipeline.load_model(model_name)
            
            # Test prompts with faces
            test_cases = [
                {
                    "name": "portrait_basic",
                    "prompt": "portrait of a beautiful woman, detailed face, high quality",
                    "negative_prompt": "blurry, low quality, distorted face",
                    "adetailer_enabled": True
                },
                {
                    "name": "portrait_no_adetailer",
                    "prompt": "portrait of a beautiful woman, detailed face, high quality", 
                    "negative_prompt": "blurry, low quality, distorted face",
                    "adetailer_enabled": False
                }
            ]
            
            results = []
            
            for i, test_case in enumerate(test_cases):
                logger.info(f"🎨 Generating test case {i+1}: {test_case['name']}")
                
                start_time = time.time()
                
                # Generate image
                result = await pipeline.generate_image(
                    prompt=test_case["prompt"],
                    negative_prompt=test_case["negative_prompt"],
                    width=512,
                    height=512,
                    num_inference_steps=20,
                    guidance_scale=7.0,
                    seed=42 + i,  # Fixed seed for reproducibility
                    enable_adetailer=test_case["adetailer_enabled"],
                    adetailer_detection_model="face",
                    adetailer_confidence=0.3
                )
                
                generation_time = time.time() - start_time
                
                # Save test image
                output_path = self.output_dir / f"test_{test_case['name']}.png"
                result["image"].save(output_path)
                
                # Analyze results
                adetailer_info = result.get("adetailer_enhancement", {})
                faces_detected = adetailer_info.get("faces_detected", 0) if adetailer_info else 0
                faces_enhanced = adetailer_info.get("faces_enhanced", 0) if adetailer_info else 0
                adetailer_applied = adetailer_info.get("enhancement_applied", False) if adetailer_info else False
                
                test_result = {
                    "test_case": test_case["name"],
                    "adetailer_enabled": test_case["adetailer_enabled"],
                    "generation_time": generation_time,
                    "inference_time": result["inference_time"],
                    "adetailer_time": result.get("adetailer_time", 0),
                    "faces_detected": faces_detected,
                    "faces_enhanced": faces_enhanced,
                    "adetailer_applied": adetailer_applied,
                    "output_path": str(output_path),
                    "image_size": result["image"].size
                }
                
                results.append(test_result)
                
                logger.info(f"✅ Test case completed:")
                logger.info(f"   ⏱️  Generation time: {generation_time:.3f}s")
                logger.info(f"   🎯 Faces detected: {faces_detected}")
                logger.info(f"   ✨ Faces enhanced: {faces_enhanced}")
                logger.info(f"   💾 Saved to: {output_path}")
            
            # Cleanup
            pipeline.cleanup()
            
            return {
                "test": "face_generation_with_adetailer",
                "status": "passed",
                "model_used": model_name,
                "test_results": results
            }
            
        except Exception as e:
            logger.error(f"❌ Face generation test failed: {e}")
            import traceback
            traceback.print_exc()
            return {
                "test": "face_generation_with_adetailer",
                "status": "failed",
                "error": str(e)
            }
    
    async def test_different_detection_models(self):
        """Test different ADetailer detection models."""
        logger.info("🧪 Testing different ADetailer detection models...")
        
        try:
            # Initialize processor to check available models
            processor = ADetailerProcessor()
            
            if not processor.enable_inpainting:
                return {
                    "test": "different_detection_models",
                    "status": "skipped",
                    "reason": "adetailer_not_available"
                }
            
            available_models = processor.get_available_models()
            processor.cleanup()
            
            # Initialize pipeline
            pipeline = ProductionDiffusionPipeline(
                device="cuda" if sys.platform != "darwin" else "cpu",
                enable_adetailer=True,
                enable_waifu2x=False
            )
            
            # Check if we have diffusion models available
            diffusion_models = pipeline.get_available_models()
            if not diffusion_models:
                return {
                    "test": "different_detection_models",
                    "status": "skipped",
                    "reason": "no_diffusion_models_available"
                }
            
            # Load first available model
            await pipeline.load_model(diffusion_models[0])
            
            # Test each detection model
            results = []
            base_prompt = "portrait of a person, detailed face, high quality"
            
            for detection_model in available_models[:2]:  # Test first 2 models to save time
                logger.info(f"🎯 Testing detection model: {detection_model}")
                
                start_time = time.time()
                
                result = await pipeline.generate_image(
                    prompt=base_prompt,
                    width=512,
                    height=512,
                    num_inference_steps=15,  # Fewer steps for testing
                    seed=123,
                    enable_adetailer=True,
                    adetailer_detection_model=detection_model,
                    adetailer_confidence=0.3
                )
                
                test_time = time.time() - start_time
                
                # Save test image
                output_path = self.output_dir / f"test_detection_{detection_model}.png"
                result["image"].save(output_path)
                
                adetailer_info = result.get("adetailer_enhancement", {})
                
                model_result = {
                    "detection_model": detection_model,
                    "test_time": test_time,
                    "faces_detected": adetailer_info.get("faces_detected", 0),
                    "faces_enhanced": adetailer_info.get("faces_enhanced", 0),
                    "enhancement_applied": adetailer_info.get("enhancement_applied", False),
                    "output_path": str(output_path)
                }
                
                results.append(model_result)
                logger.info(f"   ✅ {detection_model}: {model_result['faces_detected']} faces detected")
            
            # Cleanup
            pipeline.cleanup()
            
            return {
                "test": "different_detection_models",
                "status": "passed",
                "available_models": available_models,
                "tested_models": results
            }
            
        except Exception as e:
            logger.error(f"❌ Detection models test failed: {e}")
            return {
                "test": "different_detection_models",
                "status": "failed",
                "error": str(e)
            }
    
    async def run_all_tests(self):
        """Run all ADetailer tests."""
        logger.info("🚀 Starting ADetailer integration tests...")
        
        # List of test methods
        tests = [
            self.test_adetailer_standalone,
            self.test_pipeline_initialization,
            self.test_face_generation_with_adetailer,
            self.test_different_detection_models
        ]
        
        # Run tests
        for test_method in tests:
            try:
                result = await test_method()
                self.test_results.append(result)
                
                status_emoji = "✅" if result["status"] == "passed" else "⚠️" if result["status"] == "skipped" else "❌"
                logger.info(f"{status_emoji} Test {result['test']}: {result['status']}")
                
            except Exception as e:
                logger.error(f"❌ Test {test_method.__name__} crashed: {e}")
                self.test_results.append({
                    "test": test_method.__name__,
                    "status": "crashed",
                    "error": str(e)
                })
        
        # Print summary
        self.print_test_summary()
        
        return self.test_results
    
    def print_test_summary(self):
        """Print a summary of all test results."""
        logger.info("\n" + "="*60)
        logger.info("🧪 ADETAILER INTEGRATION TEST SUMMARY")
        logger.info("="*60)
        
        passed = sum(1 for r in self.test_results if r["status"] == "passed")
        failed = sum(1 for r in self.test_results if r["status"] == "failed")
        skipped = sum(1 for r in self.test_results if r["status"] == "skipped")
        crashed = sum(1 for r in self.test_results if r["status"] == "crashed")
        
        logger.info(f"📊 Total tests: {len(self.test_results)}")
        logger.info(f"✅ Passed: {passed}")
        logger.info(f"❌ Failed: {failed}")
        logger.info(f"⚠️  Skipped: {skipped}")
        logger.info(f"💥 Crashed: {crashed}")
        
        logger.info("\n📝 Detailed Results:")
        for result in self.test_results:
            status_emoji = {
                "passed": "✅",
                "failed": "❌", 
                "skipped": "⚠️",
                "crashed": "💥"
            }.get(result["status"], "❓")
            
            logger.info(f"   {status_emoji} {result['test']}: {result['status']}")
            if "error" in result:
                logger.info(f"      Error: {result['error']}")
            if "reason" in result:
                logger.info(f"      Reason: {result['reason']}")
        
        logger.info(f"\n📁 Test outputs saved to: {self.output_dir.absolute()}")
        logger.info("="*60)

async def main():
    """Main test function."""
    tester = ADetailerTester()
    
    try:
        await tester.run_all_tests()
        
        # Return appropriate exit code
        failed_tests = sum(1 for r in tester.test_results if r["status"] in ["failed", "crashed"])
        if failed_tests > 0:
            logger.error(f"❌ {failed_tests} tests failed")
            sys.exit(1)
        else:
            logger.info("✅ All tests completed successfully!")
            sys.exit(0)
            
    except KeyboardInterrupt:
        logger.info("🛑 Tests interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"💥 Test runner crashed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
