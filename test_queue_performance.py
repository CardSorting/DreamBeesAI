#!/usr/bin/env python3
"""
Performance Test - Compare Old vs Optimized Task Queue
====================================================

This script tests the performance difference between the old and new
task queue implementations.
"""

import time
import logging
from typing import Dict, Any

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_old_queue():
    """Test the old native task queue."""
    try:
        from native_task_queue_backup import get_task_queue, start_task_queue, stop_task_queue
        
        logger.info("🧪 Testing OLD native task queue...")
        
        start_task_queue()
        queue = get_task_queue()
        
        # Submit a simple test task
        start_time = time.time()
        
        def test_task():
            time.sleep(0.1)  # Simulate work
            return {"result": "old_queue_test"}
        
        task_id = queue.submit_task(
            "test",
            "test_session",
            test_task,
            max_retries=1,
            timeout=10.0
        )
        
        # Wait for completion (simplified - in real scenario you'd poll status)
        time.sleep(2.0)
        
        old_time = time.time() - start_time
        
        stop_task_queue()
        
        logger.info(f"⏱️ Old queue test completed in {old_time:.2f}s")
        return old_time
        
    except Exception as e:
        logger.error(f"❌ Old queue test failed: {e}")
        return None

def test_optimized_queue():
    """Test the optimized task queue."""
    try:
        from optimized_native_task_queue import get_optimized_task_queue, start_optimized_task_queue, stop_optimized_task_queue
        
        logger.info("🧪 Testing OPTIMIZED native task queue...")
        
        start_optimized_task_queue()
        queue = get_optimized_task_queue()
        
        # Submit a simple test task
        start_time = time.time()
        
        def test_task():
            time.sleep(0.1)  # Simulate work
            return {"result": "optimized_queue_test"}
        
        task_id = queue.submit_task(
            "test",
            "test_session",
            test_task,
            max_retries=1,
            timeout=10.0
        )
        
        # Wait for completion (simplified - in real scenario you'd poll status)
        time.sleep(2.0)
        
        optimized_time = time.time() - start_time
        
        stop_optimized_task_queue()
        
        logger.info(f"⏱️ Optimized queue test completed in {optimized_time:.2f}s")
        return optimized_time
        
    except Exception as e:
        logger.error(f"❌ Optimized queue test failed: {e}")
        return None

def main():
    """Run performance comparison."""
    logger.info("🚀 Starting performance comparison test...")
    
    # Test old queue
    old_time = test_old_queue()
    
    # Test optimized queue
    optimized_time = test_optimized_queue()
    
    # Compare results
    if old_time and optimized_time:
        improvement = ((old_time - optimized_time) / old_time) * 100
        logger.info("📊 Performance Comparison Results:")
        logger.info(f"   Old Queue: {old_time:.2f}s")
        logger.info(f"   Optimized Queue: {optimized_time:.2f}s")
        logger.info(f"   Improvement: {improvement:.1f}%")
        
        if improvement > 0:
            logger.info("✅ Optimized queue is FASTER!")
        else:
            logger.warning("⚠️ Optimized queue is slower - investigate!")
    else:
        logger.error("❌ Could not complete performance comparison")

if __name__ == "__main__":
    main()
