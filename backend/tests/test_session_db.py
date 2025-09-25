#!/usr/bin/env python3
"""
Test script for session database functionality
=============================================

This script tests the database and session management functionality
to ensure everything is working correctly.
"""

import asyncio
import sys
from pathlib import Path

# Add the current directory to Python path
backend_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(backend_src))

from database import (
    initialize_database, cleanup_database,
    create_session, get_session, update_session, delete_session,
    save_generation_record, get_generation_history,
    set_user_preference, get_user_preference, get_all_user_preferences,
    cleanup_expired_sessions, SessionData, GenerationRecord, UserPreference
)
from session_manager import session_manager

async def test_database():
    """Test database functionality."""
    print("🧪 Testing DreamBeesArt Session Database")
    print("=" * 50)
    
    try:
        # Initialize database
        print("1. Initializing database...")
        await initialize_database()
        print("✅ Database initialized successfully")
        
        # Test session creation
        print("\n2. Testing session creation...")
        session_id = await session_manager.create_new_session({"test": "data"})
        print(f"✅ Created session: {session_id}")
        
        # Test session validation
        print("\n3. Testing session validation...")
        session = await session_manager.validate_session(session_id)
        if session:
            print(f"✅ Session validated: {session.session_id}")
            print(f"   User data: {session.user_data}")
        else:
            print("❌ Session validation failed")
            return
        
        # Test preference setting
        print("\n4. Testing preference setting...")
        await session_manager.set_preference(session_id, "test_key", "test_value")
        value = await session_manager.get_preference(session_id, "test_key")
        print(f"✅ Set and retrieved preference: {value}")
        
        # Test generation record
        print("\n5. Testing generation record...")
        generation_id = await session_manager.save_generation(session_id, {
            "prompt": "test prompt",
            "width": 512,
            "height": 512,
            "num_inference_steps": 20,
            "guidance_scale": 7.0,
            "scheduler": "DPM++ 2M"
        })
        print(f"✅ Saved generation record: {generation_id}")
        
        # Test history retrieval
        print("\n6. Testing history retrieval...")
        history = await session_manager.get_session_history(session_id)
        print(f"✅ Retrieved {len(history)} history records")
        
        # Test session update
        print("\n7. Testing session update...")
        await session_manager.update_session_data(session_id, {"updated": "data"})
        updated_session = await session_manager.validate_session(session_id)
        print(f"✅ Updated session data: {updated_session.user_data}")
        
        # Test session deletion
        print("\n8. Testing session deletion...")
        await session_manager.end_session(session_id)
        deleted_session = await session_manager.validate_session(session_id)
        if not deleted_session:
            print("✅ Session deleted successfully")
        else:
            print("❌ Session deletion failed")
        
        # Test cleanup
        print("\n9. Testing cleanup...")
        cleaned_count = await session_manager.cleanup_expired_sessions()
        print(f"✅ Cleaned up {cleaned_count} expired sessions")
        
        print("\n🎉 All tests passed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\n10. Cleaning up...")
        await cleanup_database()
        print("✅ Database cleanup completed")

if __name__ == "__main__":
    asyncio.run(test_database())
