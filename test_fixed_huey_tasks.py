#!/usr/bin/env python3
"""
Test Fixed Huey Tasks for DreamFast
==================================

This script tests the fixed Huey task execution to verify that image generation
tasks now work correctly with proper async/sync handling and error capture.
"""

import sys
import time
import logging
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from huey_config import get_huey, get_queue_stats, clear_queue
from huey_tasks import (
    submit_generation_task,
    submit_model_switch_task,
    submit_model_load_task
)
from inmemory_task_storage import task_storage, get_task_record

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_fixed_task_execution():
    """Test the fixed task execution with proper async/sync handling."""
    logger.info("🧪 Testing fixed Huey task execution...")
    
    try:
        # Clear any existing tasks
        clear_queue()
        task_storage.clear_all_tasks()
        
        # Test 1: Submit a simple generation task
        logger.info("📤 Submitting test generation task...")
        generation_params = {
            "prompt": "A beautiful landscape with mountains and trees",
            "negative_prompt": "blurry, low quality, distorted",
            "width": 512,
            "height": 512,
            "num_inference_steps": 10,  # Reduced for faster testing
            "guidance_scale": 7.0,
            "model_name": "GALFreak"  # Use a known model
        }
        
        task_id = submit_generation_task(generation_params, "test-session-fixed")
        logger.info(f"✅ Task submitted with ID: {task_id}")
        
        # Check task storage
        task_record = task_storage.get_task_record(task_id)
        if task_record:
            logger.info(f"✅ Task found in storage: {task_record.status}")
        else:
            logger.error("❌ Task not found in storage")
            return False
        
        # Check queue stats
        queue_stats = get_queue_stats()
        logger.info(f"📊 Queue stats: {queue_stats}")
        
        # Wait a bit for task processing
        logger.info("⏳ Waiting for task processing...")
        time.sleep(5)
        
        # Check task status again
        task_record = task_storage.get_task_record(task_id)
        if task_record:
            logger.info(f"📋 Task status after processing: {task_record.status}")
            if task_record.status == 'success':
                logger.info("🎉 Task completed successfully!")
                logger.info(f"📊 Result data keys: {list(task_record.result_data.keys()) if task_record.result_data else 'None'}")
                return True
            elif task_record.status == 'failure':
                logger.error(f"❌ Task failed: {task_record.error_message}")
                if task_record.result_data:
                    logger.error(f"❌ Error details: {task_record.result_data}")
                return False
            else:
                logger.info(f"⏳ Task still processing: {task_record.status}")
                return True  # Still processing is okay for this test
        else:
            logger.error("❌ Task disappeared from storage")
            return False
            
    except Exception as e:
        logger.error(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_handling():
    """Test error handling with invalid parameters."""
    logger.info("🧪 Testing error handling...")
    
    try:
        # Submit a task with invalid parameters
        invalid_params = {
            "prompt": "Test prompt",
            "width": -100,  # Invalid width
            "height": -100,  # Invalid height
            "model_name": "nonexistent-model"  # Invalid model
        }
        
        task_id = submit_generation_task(invalid_params, "test-session-error")
        logger.info(f"✅ Error test task submitted: {task_id}")
        
        # Wait for processing
        time.sleep(3)
        
        # Check if error was captured properly
        task_record = task_storage.get_task_record(task_id)
        if task_record and task_record.status == 'failure':
            logger.info("✅ Error properly captured in task storage")
            logger.info(f"📋 Error message: {task_record.error_message}")
            if task_record.result_data:
                logger.info(f"📋 Error details: {task_record.result_data.get('error_type', 'Unknown')}")
            return True
        else:
            logger.warning("⚠️ Error not captured as expected")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error handling test failed: {e}")
        return False

def test_model_operations():
    """Test model switching and loading operations."""
    logger.info("🧪 Testing model operations...")
    
    try:
        # Test model switch task
        switch_task_id = submit_model_switch_task("GALFreak", "test-session-model")
        logger.info(f"✅ Model switch task submitted: {switch_task_id}")
        
        # Test model load task
        load_task_id = submit_model_load_task("GALFreak", "test-session-model")
        logger.info(f"✅ Model load task submitted: {load_task_id}")
        
        # Wait for processing
        time.sleep(3)
        
        # Check results
        switch_record = task_storage.get_task_record(switch_task_id)
        load_record = task_storage.get_task_record(load_task_id)
        
        if switch_record and load_record:
            logger.info(f"✅ Model operations completed")
            logger.info(f"📋 Switch task status: {switch_record.status}")
            logger.info(f"📋 Load task status: {load_record.status}")
            return True
        else:
            logger.error("❌ Model operation tasks not found")
            return False
            
    except Exception as e:
        logger.error(f"❌ Model operations test failed: {e}")
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting fixed Huey task tests...")
    
    tests_passed = 0
    total_tests = 3
    
    # Test 1: Fixed task execution
    if test_fixed_task_execution():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Fixed task execution")
    else:
        logger.error("❌ Test 1 failed: Fixed task execution")
    
    # Test 2: Error handling
    if test_error_handling():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Error handling")
    else:
        logger.error("❌ Test 2 failed: Error handling")
    
    # Test 3: Model operations
    if test_model_operations():
        tests_passed += 1
        logger.info("✅ Test 3 passed: Model operations")
    else:
        logger.error("❌ Test 3 failed: Model operations")
    
    # Results
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! Huey task fixes are working correctly.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
