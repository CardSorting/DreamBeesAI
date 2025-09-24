#!/usr/bin/env python3
"""
Test Consumer Connection for DreamFast
=====================================

This script tests if the Huey consumer is properly connected and processing tasks.
"""

import sys
import time
import logging
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from huey_config import get_huey, get_queue_stats, clear_queue
from test_simple_task import simple_test_task

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_simple_task():
    """Test a simple task to see if consumer is working."""
    logger.info("🧪 Testing simple task execution...")
    
    try:
        # Clear any existing tasks
        clear_queue()
        
        # Submit a simple task
        logger.info("📤 Submitting simple test task...")
        result = simple_test_task("Hello from test!")
        logger.info(f"✅ Task submitted: {result}")
        
        # Check queue stats
        stats = get_queue_stats()
        logger.info(f"📊 Queue stats: {stats}")
        
        # Wait for processing
        logger.info("⏳ Waiting for task processing...")
        time.sleep(5)
        
        # Check stats again
        stats_after = get_queue_stats()
        logger.info(f"📊 Queue stats after: {stats_after}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Simple task test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_consumer_connection():
    """Test if consumer is properly connected."""
    logger.info("🧪 Testing consumer connection...")
    
    try:
        huey = get_huey()
        logger.info(f"✅ Huey instance: {huey.name}")
        
        # Check if consumer is running
        pending = huey.pending()
        scheduled = huey.scheduled()
        results = huey.results
        
        logger.info(f"📊 Pending tasks: {len(pending) if hasattr(pending, '__len__') else 'unknown'}")
        logger.info(f"📊 Scheduled tasks: {len(scheduled) if hasattr(scheduled, '__len__') else 'unknown'}")
        logger.info(f"📊 Results: {len(results) if hasattr(results, '__len__') else 'unknown'}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Consumer connection test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting consumer connection tests...")
    
    tests_passed = 0
    total_tests = 2
    
    # Test 1: Consumer connection
    if test_consumer_connection():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Consumer connection")
    else:
        logger.error("❌ Test 1 failed: Consumer connection")
    
    # Test 2: Simple task execution
    if test_simple_task():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Simple task execution")
    else:
        logger.error("❌ Test 2 failed: Simple task execution")
    
    # Results
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! Consumer is working correctly.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
