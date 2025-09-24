#!/usr/bin/env python3
"""
Mock Consumer Fix Test
====================

This test creates a mock implementation that bypasses the failing Huey consumer
and uses direct image generation API calls instead.
"""

import sys
import time
import logging
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MockTaskExecutor:
    """
    Mock task executor that bypasses Huey consumer and executes tasks directly.
    This is a fallback when the Huey consumer fails to process tasks.
    """
    
    def __init__(self):
        self.pipeline = None
        self.task_results = {}
        self.task_status = {}
        logger.info("🚀 MockTaskExecutor initialized")
    
    def get_pipeline(self):
        """Get or create pipeline instance."""
        if self.pipeline is None:
            try:
                from production_pipeline import ProductionDiffusionPipeline
                self.pipeline = ProductionDiffusionPipeline()
                logger.info("✅ Pipeline instance created")
            except Exception as e:
                logger.error(f"❌ Failed to create pipeline: {e}")
                raise
        return self.pipeline
    
    def run_async_in_sync(self, coro):
        """Helper function to run async code in sync context."""
        try:
            # Try to get the current event loop
            loop = asyncio.get_running_loop()
            # If we're in an async context, we need to run in a new thread
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(asyncio.run, coro)
                return future.result()
        except RuntimeError:
            # No event loop running, we can use asyncio.run
            return asyncio.run(coro)
    
    def generate_image_mock(self, task_id: str, session_id: str, generation_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Mock image generation that bypasses Huey consumer.
        """
        start_time = time.time()
        logger.info(f"🎨 Starting mock image generation task {task_id}")
        logger.info(f"📋 Task parameters: {generation_params}")
        
        try:
            # Update task status
            self.task_status[task_id] = 'started'
            
            # Get pipeline instance
            pipeline = self.get_pipeline()
            
            # Ensure model is loaded
            model_name = generation_params.get('model_name')
            if model_name:
                try:
                    pipeline.switch_model(model_name)
                    logger.info(f"✅ Switched to model: {model_name}")
                except Exception as e:
                    logger.warning(f"⚠️ Failed to switch model {model_name}: {e}")
            
            # Load model if not already loaded
            if not pipeline.is_loaded:
                try:
                    logger.info("🔄 Loading model...")
                    self.run_async_in_sync(pipeline.load_model())
                    logger.info("✅ Loaded default model")
                except Exception as e:
                    logger.error(f"❌ Failed to load model: {e}")
                    raise
            
            # Extract generation parameters
            prompt = generation_params.get('prompt', '')
            negative_prompt = generation_params.get('negative_prompt', '')
            width = generation_params.get('width', 1024)
            height = generation_params.get('height', 1024)
            num_inference_steps = generation_params.get('num_inference_steps', 20)
            guidance_scale = generation_params.get('guidance_scale', 7.0)
            seed = generation_params.get('seed')
            scheduler = generation_params.get('scheduler', 'DPM++ 2M')
            lora_scale = generation_params.get('lora_scale')
            
            logger.info(f"🎨 Generating image: {prompt[:50]}...")
            
            # Generate image
            generation_start = time.time()
            logger.info("🚀 Starting image generation...")
            result = self.run_async_in_sync(pipeline.generate_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                seed=seed,
                scheduler=scheduler,
                lora_scale=lora_scale
            ))
            generation_time = time.time() - generation_start
            
            # Prepare result data
            result_data = {
                'image': result.get('image'),  # PIL Image object
                'inference_time': generation_time,
                'total_time': time.time() - start_time,
                'memory_usage_mb': pipeline.get_memory_usage(),
                'seed_used': result.get('seed_used', seed),
                'model_used': pipeline.current_model_path.stem if pipeline.current_model_path else 'unknown',
                'task_id': task_id,
                'session_id': session_id,
                'parameters': result.get('parameters', {}),
                'actual_dimensions': result.get('actual_dimensions', {})
            }
            
            # Update task status to success
            self.task_status[task_id] = 'success'
            self.task_results[task_id] = result_data
            
            logger.info(f"✅ Mock image generation completed for task {task_id} in {result_data['total_time']:.2f}s")
            
            return result_data
            
        except Exception as e:
            error_msg = str(e)
            import traceback
            error_traceback = traceback.format_exc()
            
            logger.error(f"❌ Mock image generation failed for task {task_id}: {error_msg}")
            logger.error(f"❌ Full traceback: {error_traceback}")
            
            # Update task status to failure with detailed error info
            error_data = {
                'error_message': error_msg,
                'error_type': type(e).__name__,
                'error_traceback': error_traceback,
                'task_id': task_id,
                'session_id': session_id,
                'generation_params': generation_params
            }
            self.task_status[task_id] = 'failure'
            self.task_results[task_id] = error_data
            
            raise
    
    def get_task_status(self, task_id: str) -> str:
        """Get task status."""
        return self.task_status.get(task_id, 'pending')
    
    def get_task_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task result."""
        return self.task_results.get(task_id)

# Global mock executor instance
mock_executor = MockTaskExecutor()

def submit_mock_generation_task(generation_params: Dict[str, Any], session_id: str) -> str:
    """
    Submit a mock image generation task that bypasses Huey consumer.
    
    Args:
        generation_params: Generation parameters
        session_id: Session identifier
        
    Returns:
        Task ID
    """
    import uuid
    
    task_id = str(uuid.uuid4())
    
    logger.info(f"📤 Submitting mock generation task {task_id}")
    
    # Execute task immediately (bypassing consumer)
    try:
        result = mock_executor.generate_image_mock(task_id, session_id, generation_params)
        logger.info(f"✅ Mock task {task_id} completed successfully")
        return task_id
    except Exception as e:
        logger.error(f"❌ Mock task {task_id} failed: {e}")
        raise

def get_mock_task_status(task_id: str) -> str:
    """Get mock task status."""
    return mock_executor.get_task_status(task_id)

def get_mock_task_result(task_id: str) -> Optional[Dict[str, Any]]:
    """Get mock task result."""
    return mock_executor.get_task_result(task_id)

def test_mock_consumer_fix():
    """Test the mock consumer fix implementation."""
    logger.info("🧪 Testing mock consumer fix...")
    
    try:
        # Test parameters
        generation_params = {
            'prompt': 'A beautiful landscape with mountains and a lake',
            'negative_prompt': 'blurry, low quality',
            'width': 1024,
            'height': 1024,
            'num_inference_steps': 10,  # Reduced for faster testing
            'guidance_scale': 7.0,
            'seed': 42,
            'model_name': None  # Use default model
        }
        
        session_id = "test_session_123"
        
        logger.info("📤 Submitting mock generation task...")
        start_time = time.time()
        
        # Submit task
        task_id = submit_mock_generation_task(generation_params, session_id)
        
        execution_time = time.time() - start_time
        
        logger.info(f"✅ Task {task_id} completed in {execution_time:.2f}s")
        
        # Check task status
        status = get_mock_task_status(task_id)
        logger.info(f"📊 Task status: {status}")
        
        # Get task result
        result = get_mock_task_result(task_id)
        if result:
            logger.info(f"📊 Task result keys: {list(result.keys())}")
            if 'image' in result:
                logger.info(f"✅ Image generated successfully: {result['image']}")
            if 'inference_time' in result:
                logger.info(f"⏱️ Inference time: {result['inference_time']:.2f}s")
            if 'total_time' in result:
                logger.info(f"⏱️ Total time: {result['total_time']:.2f}s")
            if 'memory_usage_mb' in result:
                logger.info(f"💾 Memory usage: {result['memory_usage_mb']:.2f}MB")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Mock consumer fix test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_multiple_tasks():
    """Test multiple mock tasks to ensure they work reliably."""
    logger.info("🧪 Testing multiple mock tasks...")
    
    try:
        tasks = []
        
        # Submit multiple tasks
        for i in range(3):
            generation_params = {
                'prompt': f'Test image {i+1}: A beautiful landscape',
                'negative_prompt': 'blurry, low quality',
                'width': 512,  # Smaller for faster testing
                'height': 512,
                'num_inference_steps': 5,  # Very reduced for faster testing
                'guidance_scale': 7.0,
                'seed': 42 + i
            }
            
            session_id = f"test_session_{i+1}"
            
            logger.info(f"📤 Submitting task {i+1}/3...")
            task_id = submit_mock_generation_task(generation_params, session_id)
            tasks.append(task_id)
            
            # Small delay between tasks
            time.sleep(1)
        
        logger.info(f"✅ All {len(tasks)} tasks submitted successfully")
        
        # Check all task statuses
        for i, task_id in enumerate(tasks):
            status = get_mock_task_status(task_id)
            logger.info(f"📊 Task {i+1} ({task_id[:8]}...) status: {status}")
            
            if status == 'success':
                result = get_mock_task_result(task_id)
                if result and 'total_time' in result:
                    logger.info(f"⏱️ Task {i+1} completed in {result['total_time']:.2f}s")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Multiple tasks test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting mock consumer fix tests...")
    
    tests_passed = 0
    total_tests = 2
    
    # Test 1: Single mock task
    logger.info("\n" + "="*50)
    logger.info("TEST 1: Single Mock Task")
    logger.info("="*50)
    
    if test_mock_consumer_fix():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Single Mock Task")
    else:
        logger.error("❌ Test 1 failed: Single Mock Task")
    
    # Test 2: Multiple mock tasks
    logger.info("\n" + "="*50)
    logger.info("TEST 2: Multiple Mock Tasks")
    logger.info("="*50)
    
    if test_multiple_tasks():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Multiple Mock Tasks")
    else:
        logger.error("❌ Test 2 failed: Multiple Mock Tasks")
    
    # Results
    logger.info("\n" + "="*50)
    logger.info("FINAL RESULTS")
    logger.info("="*50)
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! Mock consumer fix is working.")
        logger.info("💡 You can now use this mock implementation to bypass the failing Huey consumer.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
