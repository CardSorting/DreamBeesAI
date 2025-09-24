#!/usr/bin/env python3
"""
Test Huey Integration for DreamFast
==================================

This script tests the Huey task queue integration.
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
    submit_model_load_task,
    submit_cleanup_task
)
from inmemory_task_storage import task_storage, get_task_record

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_huey_configuration():
    """Test Huey configuration."""
    logger.info("🧪 Testing Huey configuration...")
    
    try:
        huey = get_huey()
        logger.info(f"✅ Huey instance created: {huey.name}")
        
        # Test queue stats
        stats = get_queue_stats()
        logger.info(f"✅ Queue stats: {stats}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Huey configuration test failed: {e}")
        return False

def test_task_submission():
    """Test task submission."""
    logger.info("🧪 Testing task submission...")
    
    try:
        # Test generation task submission
        generation_params = {
            "prompt": "A beautiful landscape",
            "negative_prompt": "blurry, low quality",
            "width": 512,
            "height": 512,
            "num_inference_steps": 10,
            "guidance_scale": 7.0,
            "model_name": "test-model"
        }
        
        task_id = submit_generation_task(generation_params, "test-session")
        logger.info(f"✅ Generation task submitted: {task_id}")
        
        # Test model switch task submission
        switch_task_id = submit_model_switch_task("test-model", "test-session")
        logger.info(f"✅ Model switch task submitted: {switch_task_id}")
        
        # Test model load task submission
        load_task_id = submit_model_load_task("test-model", "test-session")
        logger.info(f"✅ Model load task submitted: {load_task_id}")
        
        # Test cleanup task submission
        cleanup_task_id = submit_cleanup_task("test-session")
        logger.info(f"✅ Cleanup task submitted: {cleanup_task_id}")
        
        return [task_id, switch_task_id, load_task_id, cleanup_task_id]
    except Exception as e:
        logger.error(f"❌ Task submission test failed: {e}")
        return []

def test_task_storage():
    """Test task storage."""
    logger.info("🧪 Testing task storage...")
    
    try:
        # Get queue stats
        stats = task_storage.get_queue_stats()
        logger.info(f"✅ Task storage stats: {stats}")
        
        # Get all tasks
        all_tasks = task_storage.get_all_tasks()
        logger.info(f"✅ Total tasks in storage: {len(all_tasks)}")
        
        # Get session tasks
        session_tasks = task_storage.get_session_tasks("test-session")
        logger.info(f"✅ Tasks for test-session: {len(session_tasks)}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Task storage test failed: {e}")
        return False

def test_task_status(task_ids):
    """Test task status checking."""
    logger.info("🧪 Testing task status checking...")
    
    try:
        for task_id in task_ids:
            task_record = task_storage.get_task_record(task_id)
            if task_record:
                logger.info(f"✅ Task {task_id}: {task_record.status}")
            else:
                logger.warning(f"⚠️ Task {task_id} not found in storage")
        
        return True
    except Exception as e:
        logger.error(f"❌ Task status test failed: {e}")
        return False

def test_queue_operations():
    """Test queue operations."""
    logger.info("🧪 Testing queue operations...")
    
    try:
        # Get initial stats
        initial_stats = get_queue_stats()
        logger.info(f"✅ Initial queue stats: {initial_stats}")
        
        # Clear queue
        clear_queue()
        logger.info("✅ Queue cleared")
        
        # Get stats after clearing
        cleared_stats = get_queue_stats()
        logger.info(f"✅ Queue stats after clearing: {cleared_stats}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Queue operations test failed: {e}")
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting Huey integration tests...")
    
    tests_passed = 0
    total_tests = 5
    
    # Test 1: Huey configuration
    if test_huey_configuration():
        tests_passed += 1
    
    # Test 2: Task submission
    task_ids = test_task_submission()
    if task_ids:
        tests_passed += 1
    
    # Test 3: Task storage
    if test_task_storage():
        tests_passed += 1
    
    # Test 4: Task status
    if task_ids and test_task_status(task_ids):
        tests_passed += 1
    
    # Test 5: Queue operations
    if test_queue_operations():
        tests_passed += 1
    
    # Results
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! Huey integration is working correctly.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
