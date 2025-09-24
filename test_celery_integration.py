#!/usr/bin/env python3
"""
Test Celery Integration for DreamFast
=====================================

Simple test script to verify Celery setup and task execution.
"""

import asyncio
import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

async def test_celery_setup():
    """Test basic Celery setup and configuration."""
    print("🧪 Testing Celery Integration...")
    
    try:
        # Test Celery app import
        from celery_app import celery_app, submit_generation_task, get_task_status, get_queue_stats
        print("✅ Celery app imported successfully")
        
        # Test Celery configuration
        print(f"📋 Broker URL: {celery_app.conf.broker_url}")
        print(f"📋 Result Backend: {celery_app.conf.result_backend}")
        print(f"📋 Worker Concurrency: {celery_app.conf.worker_concurrency}")
        
        # Test queue stats
        print("\n📊 Testing queue stats...")
        stats = get_queue_stats()
        print(f"📊 Queue stats: {stats}")
        
        # Test task submission (without actually running generation)
        print("\n🚀 Testing task submission...")
        test_request = {
            'prompt': 'test prompt',
            'negative_prompt': 'test negative',
            'width': 512,
            'height': 512,
            'num_inference_steps': 1,  # Very short for testing
            'guidance_scale': 7.0,
            'seed': None,
            'scheduler': 'DPM++ 2M',
            'model_name': None,
            'lora_scale': None,
        }
        
        task_id = submit_generation_task(test_request, "test-session")
        print(f"✅ Task submitted with ID: {task_id}")
        
        # Test task status retrieval
        print("\n📋 Testing task status retrieval...")
        status = get_task_status(task_id)
        print(f"📋 Task status: {status}")
        
        print("\n🎉 Celery integration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Celery integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_database_integration():
    """Test database integration with Celery."""
    print("\n🧪 Testing Database Integration...")
    
    try:
        from database import initialize_database, get_queue_stats, TaskQueueRecord
        from datetime import datetime
        
        # Initialize database
        await initialize_database()
        print("✅ Database initialized")
        
        # Test queue stats from database
        stats = await get_queue_stats()
        print(f"📊 Database queue stats: {stats}")
        
        # Test task record creation
        test_record = TaskQueueRecord(
            task_id="test-task-123",
            session_id="test-session",
            task_type="generation",
            status="pending",
            request_data={"prompt": "test"},
            created_at=datetime.utcnow(),
            priority=0
        )
        
        from database import create_task_record
        record_id = await create_task_record(test_record)
        print(f"✅ Task record created with ID: {record_id}")
        
        # Test task status update
        from database import update_task_status
        await update_task_status("test-task-123", "started")
        print("✅ Task status updated")
        
        # Test task retrieval
        from database import get_task_record
        retrieved_record = await get_task_record("test-task-123")
        if retrieved_record:
            print(f"✅ Task record retrieved: {retrieved_record.status}")
        else:
            print("❌ Failed to retrieve task record")
        
        print("🎉 Database integration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Database integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run all tests."""
    print("🚀 Starting DreamFast Celery Integration Tests")
    print("=" * 50)
    
    # Test database integration first
    db_success = await test_database_integration()
    
    # Test Celery integration
    celery_success = await test_celery_setup()
    
    print("\n" + "=" * 50)
    print("📋 Test Results:")
    print(f"   Database Integration: {'✅ PASS' if db_success else '❌ FAIL'}")
    print(f"   Celery Integration: {'✅ PASS' if celery_success else '❌ FAIL'}")
    
    if db_success and celery_success:
        print("\n🎉 All tests passed! Celery integration is ready.")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
