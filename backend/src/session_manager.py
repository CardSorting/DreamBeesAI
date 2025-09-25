#!/usr/bin/env python3
"""
Session Manager for DreamBeesArt
============================

This module provides session management functionality including:
- Session creation and validation
- User data persistence
- Generation history tracking
- User preferences management
"""

import uuid
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from fastapi import HTTPException, status

from database import (
    create_session, get_session, update_session, delete_session,
    save_generation_record, get_generation_history,
    set_user_preference, get_user_preference, get_all_user_preferences,
    cleanup_expired_sessions, SessionData, GenerationRecord, UserPreference
)

logger = logging.getLogger(__name__)

class SessionManager:
    """Manages user sessions and persistence."""
    
    def __init__(self, session_timeout_hours: int = 24):
        self.session_timeout_hours = session_timeout_hours
    
    async def create_new_session(self, user_data: Optional[Dict[str, Any]] = None, 
                                session_name: Optional[str] = None,
                                session_description: Optional[str] = None) -> str:
        """Create a new session and return the session ID."""
        session_id = str(uuid.uuid4())
        
        try:
            # Generate a more user-friendly session name if not provided
            if not session_name:
                timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
                session_name = f"Session {timestamp}"
            
            session_data = await create_session(
                session_id=session_id,
                user_data=user_data,
                expires_hours=self.session_timeout_hours,
                session_name=session_name,
                session_description=session_description
            )
            
            logger.info(f"✅ Created new session: {session_id} (UUID: {session_data.session_uuid})")
            return session_id
            
        except Exception as e:
            logger.error(f"❌ Failed to create session: {e}")
            # Try with a different session_id if there's a collision
            try:
                fallback_id = f"{session_id}-retry"
                session_data = await create_session(
                    session_id=fallback_id,
                    user_data=user_data,
                    expires_hours=self.session_timeout_hours,
                    session_name=session_name or f"Session {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
                    session_description=session_description
                )
                logger.info(f"✅ Created fallback session: {fallback_id} (UUID: {session_data.session_uuid})")
                return fallback_id
            except Exception as fallback_error:
                logger.error(f"❌ Failed to create fallback session: {fallback_error}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create session after retry"
                )
    
    async def validate_session(self, session_id: str) -> Optional[SessionData]:
        """Validate and return session data if valid with enhanced error recovery."""
        if not session_id or not session_id.strip():
            logger.warning("⚠️  Empty or invalid session ID provided")
            return None
        
        try:
            session = await get_session(session_id.strip())
            
            if not session:
                logger.warning(f"⚠️  Session not found: {session_id}")
                return None
            
            if not session.is_active:
                logger.warning(f"⚠️  Session inactive: {session_id}")
                return None
            
            # Check if session has expired
            now = datetime.utcnow()
            if session.expires_at < now:
                logger.warning(f"⚠️  Session expired: {session_id} (expired at: {session.expires_at})")
                # Mark session as inactive
                try:
                    await delete_session(session_id)
                except Exception as cleanup_error:
                    logger.error(f"❌ Failed to cleanup expired session {session_id}: {cleanup_error}")
                return None
            
            # Update last access time and extend expiry
            try:
                await update_session(session_id, session.user_data, extend_expiry=True)
            except Exception as update_error:
                logger.warning(f"⚠️  Failed to update session access time for {session_id}: {update_error}")
                # Continue with validation even if update fails
            
            logger.debug(f"✅ Session validated: {session_id} (UUID: {session.session_uuid})")
            return session
            
        except Exception as e:
            logger.error(f"❌ Failed to validate session {session_id}: {e}")
            # Try to clean up potentially corrupted session data
            try:
                await delete_session(session_id)
                logger.info(f"🧹 Cleaned up potentially corrupted session: {session_id}")
            except Exception as cleanup_error:
                logger.error(f"❌ Failed to cleanup corrupted session {session_id}: {cleanup_error}")
            return None
    
    async def update_session_data(self, session_id: str, user_data: Dict[str, Any]) -> bool:
        """Update session user data."""
        try:
            await update_session(session_id, user_data, extend_expiry=True)
            logger.info(f"✅ Updated session data: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to update session data {session_id}: {e}")
            return False
    
    async def end_session(self, session_id: str) -> bool:
        """End a session."""
        try:
            await delete_session(session_id)
            logger.info(f"✅ Ended session: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to end session {session_id}: {e}")
            return False
    
    async def save_generation(self, session_id: str, generation_data: Dict[str, Any]) -> int:
        """Save a generation record to the session history."""
        try:
            record = GenerationRecord(
                session_id=session_id,
                prompt=generation_data.get("prompt", ""),
                negative_prompt=generation_data.get("negative_prompt"),
                width=generation_data.get("width", 512),
                height=generation_data.get("height", 512),
                num_inference_steps=generation_data.get("num_inference_steps", 20),
                guidance_scale=generation_data.get("guidance_scale", 7.0),
                seed=generation_data.get("seed"),
                scheduler=generation_data.get("scheduler", "DPM++ 2M"),
                model_name=generation_data.get("model_name"),
                lora_scale=generation_data.get("lora_scale"),
                image_path=generation_data.get("image_path"),
                generation_metadata=generation_data.get("metadata"),
                created_at=datetime.utcnow()
            )
            
            record_id = await save_generation_record(record)
            logger.info(f"✅ Saved generation record {record_id} for session {session_id}")
            return record_id
            
        except Exception as e:
            logger.error(f"❌ Failed to save generation record for session {session_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save generation record"
            )
    
    async def get_session_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get generation history for a session."""
        try:
            records = await get_generation_history(session_id, limit)
            
            # Convert to dict format for API response
            history = []
            for record in records:
                history.append({
                    "id": record.id,
                    "prompt": record.prompt,
                    "negative_prompt": record.negative_prompt,
                    "width": record.width,
                    "height": record.height,
                    "num_inference_steps": record.num_inference_steps,
                    "guidance_scale": record.guidance_scale,
                    "seed": record.seed,
                    "scheduler": record.scheduler,
                    "model_name": record.model_name,
                    "lora_scale": record.lora_scale,
                    "image_path": record.image_path,
                    "metadata": record.generation_metadata,
                    "created_at": record.created_at.isoformat()
                })
            
            return history
            
        except Exception as e:
            logger.error(f"❌ Failed to get session history for {session_id}: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get session history"
            )
    
    async def set_preference(self, session_id: str, key: str, value: str) -> bool:
        """Set a user preference."""
        try:
            await set_user_preference(session_id, key, value)
            logger.info(f"✅ Set preference {key} for session {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to set preference {key} for session {session_id}: {e}")
            return False
    
    async def get_preference(self, session_id: str, key: str) -> Optional[str]:
        """Get a user preference."""
        try:
            return await get_user_preference(session_id, key)
            
        except Exception as e:
            logger.error(f"❌ Failed to get preference {key} for session {session_id}: {e}")
            return None
    
    async def get_all_preferences(self, session_id: str) -> Dict[str, str]:
        """Get all user preferences."""
        try:
            return await get_all_user_preferences(session_id)
            
        except Exception as e:
            logger.error(f"❌ Failed to get preferences for session {session_id}: {e}")
            return {}
    
    async def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions with enhanced error handling."""
        try:
            count = await cleanup_expired_sessions()
            logger.info(f"🧹 Cleaned up {count} expired sessions")
            return count
            
        except Exception as e:
            logger.error(f"❌ Failed to cleanup expired sessions: {e}")
            return 0
    
    async def cleanup_orphaned_data(self) -> Dict[str, int]:
        """Clean up orphaned data (preferences and history without valid sessions)."""
        try:
            from database import cleanup_orphaned_data
            result = await cleanup_orphaned_data()
            logger.info(f"🧹 Cleaned up orphaned data: {result}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Failed to cleanup orphaned data: {e}")
            return {"preferences": 0, "history": 0, "tasks": 0}
    
    async def get_session_stats(self) -> Dict[str, Any]:
        """Get comprehensive session statistics."""
        try:
            from database import get_session_stats
            stats = await get_session_stats()
            logger.debug(f"📊 Session stats: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"❌ Failed to get session stats: {e}")
            return {"active_sessions": 0, "expired_sessions": 0, "total_sessions": 0}

# Global session manager instance
session_manager = SessionManager()

# Session middleware dependency
async def get_session_id(session_id: Optional[str] = None) -> Optional[str]:
    """Get or create session ID from request."""
    if session_id:
        # Validate existing session
        session = await session_manager.validate_session(session_id)
        if session:
            return session_id
    
    # Create new session if none provided or invalid
    return await session_manager.create_new_session()

# Common session preferences
class SessionPreferences:
    """Common session preference keys."""
    DEFAULT_MODEL = "default_model"
    DEFAULT_WIDTH = "default_width"
    DEFAULT_HEIGHT = "default_height"
    DEFAULT_STEPS = "default_steps"
    DEFAULT_CFG = "default_cfg"
    DEFAULT_SCHEDULER = "default_scheduler"
    DEFAULT_LORA_SCALE = "default_lora_scale"
    UI_THEME = "ui_theme"
    AUTO_SAVE_IMAGES = "auto_save_images"
    SHOW_METADATA = "show_metadata"
    GALLERY_VIEW = "gallery_view"

# Default preferences
DEFAULT_PREFERENCES = {
    SessionPreferences.DEFAULT_WIDTH: "512",
    SessionPreferences.DEFAULT_HEIGHT: "512",
    SessionPreferences.DEFAULT_STEPS: "20",
    SessionPreferences.DEFAULT_CFG: "7.0",
    SessionPreferences.DEFAULT_SCHEDULER: "DPM++ 2M",
    SessionPreferences.DEFAULT_LORA_SCALE: "1.0",
    SessionPreferences.UI_THEME: "dark",
    SessionPreferences.AUTO_SAVE_IMAGES: "true",
    SessionPreferences.SHOW_METADATA: "true",
    SessionPreferences.GALLERY_VIEW: "grid"
}

async def initialize_session_preferences(session_id: str):
    """Initialize default preferences for a new session."""
    try:
        for key, value in DEFAULT_PREFERENCES.items():
            await session_manager.set_preference(session_id, key, value)
        
        logger.info(f"✅ Initialized default preferences for session {session_id}")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize preferences for session {session_id}: {e}")

if __name__ == "__main__":
    # Test session manager
    import asyncio
    
    async def test_session_manager():
        from database import initialize_database, cleanup_database
        
        await initialize_database()
        
        # Test session creation
        session_id = await session_manager.create_new_session({"test": "data"})
        print(f"✅ Created session: {session_id}")
        
        # Test session validation
        session = await session_manager.validate_session(session_id)
        print(f"✅ Validated session: {session.user_data}")
        
        # Test preference setting
        await session_manager.set_preference(session_id, "test_key", "test_value")
        value = await session_manager.get_preference(session_id, "test_key")
        print(f"✅ Set and got preference: {value}")
        
        # Test generation record
        generation_id = await session_manager.save_generation(session_id, {
            "prompt": "test prompt",
            "width": 512,
            "height": 512
        })
        print(f"✅ Saved generation record: {generation_id}")
        
        # Test history retrieval
        history = await session_manager.get_session_history(session_id)
        print(f"✅ Retrieved history: {len(history)} records")
        
        await cleanup_database()
        print("✅ Session manager test completed")
    
    asyncio.run(test_session_manager())
