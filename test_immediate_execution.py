#!/usr/bin/env python3
"""
Test Immediate Execution for DreamFast
=====================================

This script tests Huey tasks with immediate execution to verify the fixes work.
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

def test_immediate_execution():
    """Test task execution with immediate mode."""
    logger.info("🧪 Testing immediate execution mode...")
    
    try:
        # Import and configure Huey for immediate execution
        from huey import MemoryHuey, MemoryStorage
        
        # Create a new Huey instance with immediate execution
        immediate_huey = MemoryHuey(
            name='dreamfast-immediate',
            storage=MemoryStorage(),
            immediate=True,  # Execute tasks immediately
            utc=True
        )
        
        # Create a simple test task
        @immediate_huey.task()
        def test_task(message):
            logger.info(f"✅ Test task executed: {message}")
            return f"Task completed: {message}"
        
        # Submit and execute task
        logger.info("📤 Submitting test task with immediate execution...")
        result = test_task("Hello from immediate execution!")
        logger.info(f"✅ Task result: {result}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Immediate execution test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fixed_tasks_immediate():
    """Test the fixed tasks with immediate execution."""
    logger.info("🧪 Testing fixed tasks with immediate execution...")
    
    try:
        # Import the fixed tasks
        from huey_tasks import generate_image_task
        from inmemory_task_storage import task_storage
        
        # Create a simple generation task
        task_id = "test-immediate-task"
        session_id = "test-session-immediate"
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
        from inmemory_task_storage import InMemoryTaskRecord
        task_record = InMemoryTaskRecord(
            task_id=task_id,
            session_id=session_id,
            task_type='image_generation',
            status='pending',
            request_data=generation_params
        )
        task_storage.create_task_record(task_record)
        
        logger.info("📤 Executing fixed task directly...")
        
        # Execute the task function directly (bypassing Huey decorator)
        # Get the actual function from the Huey task
        task_func = generate_image_task.fn
        result = task_func(task_id, session_id, generation_params)
        
        logger.info(f"✅ Task executed successfully!")
        logger.info(f"📊 Result type: {type(result)}")
        logger.info(f"📊 Result: {result}")
        
        # Check task status
        updated_record = task_storage.get_task_record(task_id)
        if updated_record:
            logger.info(f"📋 Final task status: {updated_record.status}")
            if updated_record.status == 'success':
                logger.info("🎉 Task completed successfully!")
                return True
            else:
                logger.error(f"❌ Task failed: {updated_record.error_message}")
                return False
        else:
            logger.error("❌ Task record not found")
            return False
        
    except Exception as e:
        logger.error(f"❌ Fixed tasks immediate test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting immediate execution tests...")
    
    tests_passed = 0
    total_tests = 2
    
    # Test 1: Basic immediate execution
    if test_immediate_execution():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Basic immediate execution")
    else:
        logger.error("❌ Test 1 failed: Basic immediate execution")
    
    # Test 2: Fixed tasks immediate execution
    if test_fixed_tasks_immediate():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Fixed tasks immediate execution")
    else:
        logger.error("❌ Test 2 failed: Fixed tasks immediate execution")
    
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
