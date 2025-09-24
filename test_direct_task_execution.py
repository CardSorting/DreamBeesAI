#!/usr/bin/env python3
"""
Test Direct Task Execution for DreamFast
=======================================

This script tests the fixed task functions directly without Huey decorators.
"""

import sys
import time
import logging
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_direct_task_execution():
    """Test the task function directly without Huey decorator."""
    logger.info("🧪 Testing direct task execution...")
    
    try:
        # Import the task function directly from the module
        import huey_tasks
        
        # Create a simple generation task
        task_id = "test-direct-task"
        session_id = "test-session-direct"
        generation_params = {
            "prompt": "A simple test image",
            "negative_prompt": "blurry",
            "width": 512,
            "height": 512,
            "num_inference_steps": 5,  # Very few steps for quick testing
            "guidance_scale": 7.0,
            "model_name": "GALFreak"
        }
        
        # Create task record
        from inmemory_task_storage import task_storage, InMemoryTaskRecord
        task_record = InMemoryTaskRecord(
            task_id=task_id,
            session_id=session_id,
            task_type='image_generation',
            status='pending',
            request_data=generation_params
        )
        task_storage.create_task_record(task_record)
        
        logger.info("📤 Executing task function directly...")
        
        # Get the actual function from the module (without Huey decorator)
        # We need to access the original function before it was decorated
        import inspect
        
        # Find the original function in the module
        for name, obj in inspect.getmembers(huey_tasks):
            if name == 'generate_image_task':
                # Get the original function from the Huey task wrapper
                if hasattr(obj, 'fn'):
                    task_func = obj.fn
                elif hasattr(obj, '_fn'):
                    task_func = obj._fn
                else:
                    # Try to get the function from the task wrapper
                    task_func = obj
                break
        else:
            raise ValueError("Could not find generate_image_task function")
        
        # Execute the task function directly
        result = task_func(task_id, session_id, generation_params)
        
        logger.info(f"✅ Task executed successfully!")
        logger.info(f"📊 Result type: {type(result)}")
        logger.info(f"📊 Result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
        
        # Check task status
        updated_record = task_storage.get_task_record(task_id)
        if updated_record:
            logger.info(f"📋 Final task status: {updated_record.status}")
            if updated_record.status == 'success':
                logger.info("🎉 Task completed successfully!")
                logger.info(f"📊 Result data keys: {list(updated_record.result_data.keys()) if updated_record.result_data else 'None'}")
                return True
            else:
                logger.error(f"❌ Task failed: {updated_record.error_message}")
                if updated_record.result_data:
                    logger.error(f"❌ Error details: {updated_record.result_data}")
                return False
        else:
            logger.error("❌ Task record not found")
            return False
        
    except Exception as e:
        logger.error(f"❌ Direct task execution test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_simple_pipeline_operation():
    """Test a simple pipeline operation to verify the fixes work."""
    logger.info("🧪 Testing simple pipeline operation...")
    
    try:
        from production_pipeline import ProductionDiffusionPipeline
        from huey_tasks import run_async_in_sync
        
        # Create pipeline instance
        pipeline = ProductionDiffusionPipeline()
        logger.info("✅ Pipeline instance created")
        
        # Test model discovery
        models = pipeline.get_available_models()
        logger.info(f"📊 Available models: {models}")
        
        if not models:
            logger.warning("⚠️ No models available, skipping pipeline test")
            return True
        
        # Test model switching
        fallback_model = pipeline.get_fallback_model()
        if fallback_model:
            logger.info(f"🔄 Switching to fallback model: {fallback_model}")
            switch_result = pipeline.switch_model(fallback_model)
            logger.info(f"✅ Model switch result: {switch_result}")
        
        # Test async/sync compatibility
        logger.info("🔄 Testing async/sync compatibility...")
        try:
            # This should work with our run_async_in_sync helper
            load_result = run_async_in_sync(pipeline.load_model())
            logger.info(f"✅ Model load result: {load_result}")
            return True
        except Exception as e:
            logger.error(f"❌ Async/sync test failed: {e}")
            return False
        
    except Exception as e:
        logger.error(f"❌ Simple pipeline operation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting direct task execution tests...")
    
    tests_passed = 0
    total_tests = 2
    
    # Test 1: Simple pipeline operation
    if test_simple_pipeline_operation():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Simple pipeline operation")
    else:
        logger.error("❌ Test 1 failed: Simple pipeline operation")
    
    # Test 2: Direct task execution
    if test_direct_task_execution():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Direct task execution")
    else:
        logger.error("❌ Test 2 failed: Direct task execution")
    
    # Results
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! The fixes work correctly.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
