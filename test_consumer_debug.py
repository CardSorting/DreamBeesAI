#!/usr/bin/env python3
"""
Debug Huey Consumer Issues
========================

This script debugs why the Huey consumer is not processing tasks.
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

def test_huey_configuration():
    """Test Huey configuration and consumer connection."""
    logger.info("🧪 Testing Huey configuration...")
    
    try:
        from huey_config import get_huey, get_queue_stats, clear_queue
        from test_simple_task import simple_test_task
        
        # Get Huey instance
        huey = get_huey()
        logger.info(f"✅ Huey instance: {huey.name}")
        logger.info(f"✅ Huey type: {type(huey)}")
        logger.info(f"✅ Huey immediate: {huey.immediate}")
        logger.info(f"✅ Huey eager: {huey.eager}")
        
        # Clear any existing tasks
        clear_queue()
        
        # Submit a simple task
        logger.info("📤 Submitting simple test task...")
        result = simple_test_task("Hello from debug test!")
        logger.info(f"✅ Task submitted: {result}")
        
        # Check queue stats
        stats = get_queue_stats()
        logger.info(f"📊 Queue stats: {stats}")
        
        # Wait for processing
        logger.info("⏳ Waiting 15 seconds for task processing...")
        time.sleep(15)
        
        # Check stats again
        stats_after = get_queue_stats()
        logger.info(f"📊 Queue stats after: {stats_after}")
        
        # Check if task was processed
        if stats_after['pending'] < stats['pending']:
            logger.info("✅ Task was processed by consumer!")
            return True
        else:
            logger.warning("⚠️ Task was not processed - consumer issue confirmed")
            return False
            
    except Exception as e:
        logger.error(f"❌ Huey configuration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_immediate_execution():
    """Test immediate execution mode."""
    logger.info("🧪 Testing immediate execution mode...")
    
    try:
        from huey_config import get_huey
        from test_simple_task import simple_test_task
        
        # Get Huey instance
        huey = get_huey()
        
        # Temporarily enable immediate execution
        original_immediate = huey.immediate
        huey.immediate = True
        
        logger.info("📤 Submitting task with immediate execution...")
        result = simple_test_task("Hello from immediate test!")
        logger.info(f"✅ Task result: {result}")
        
        # Restore original setting
        huey.immediate = original_immediate
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Immediate execution test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_consumer_process():
    """Test if consumer process is actually running and processing tasks."""
    logger.info("🧪 Testing consumer process...")
    
    try:
        import subprocess
        import os
        
        # Check if consumer process is running
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        consumer_processes = [line for line in result.stdout.split('\n') if 'start_huey_consumer.py' in line]
        
        if consumer_processes:
            logger.info(f"✅ Consumer process found: {len(consumer_processes)} processes")
            for proc in consumer_processes:
                logger.info(f"   {proc}")
        else:
            logger.error("❌ No consumer process found")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Consumer process test failed: {e}")
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting Huey consumer debug tests...")
    
    tests_passed = 0
    total_tests = 3
    
    # Test 1: Consumer Process
    if test_consumer_process():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Consumer Process")
    else:
        logger.error("❌ Test 1 failed: Consumer Process")
    
    # Test 2: Huey Configuration
    if test_huey_configuration():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Huey Configuration")
    else:
        logger.error("❌ Test 2 failed: Huey Configuration")
    
    # Test 3: Immediate Execution
    if test_immediate_execution():
        tests_passed += 1
        logger.info("✅ Test 3 passed: Immediate Execution")
    else:
        logger.error("❌ Test 3 failed: Immediate Execution")
    
    # Results
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! Consumer should be working.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
