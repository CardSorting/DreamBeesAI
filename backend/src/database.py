#!/usr/bin/env python3
"""
Database Configuration and Schema for DreamBeesArt
==============================================

This module provides:
- Drizzle ORM configuration with SQLite
- Database schema definitions for session persistence
- Database connection and migration utilities
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import json

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import aiosqlite

# Set up logging
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_PATH = Path(__file__).parent / "dreambeesart.db"
DATABASE_URL = f"sqlite+aiosqlite:///{DATABASE_PATH}"

# SQLAlchemy Base
Base = declarative_base()

# Global database instance
async_session: Optional[AsyncSession] = None

# Database Schema Definitions
class UserSessions(Base):
    """User session storage table."""
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, unique=True, nullable=False)
    session_uuid = Column(String, unique=True, nullable=False)  # Additional UUID field for easier management
    session_name = Column(String)  # User-friendly session name
    session_description = Column(Text)  # Optional session description
    user_data = Column(Text)  # JSON string
    created_at = Column(String, nullable=False)
    updated_at = Column(String, nullable=False)
    expires_at = Column(String, nullable=False)
    is_active = Column(Integer, nullable=False, default=1)  # 1 for active, 0 for inactive

class GenerationHistory(Base):
    """Image generation history table."""
    __tablename__ = "generation_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, nullable=False)
    prompt = Column(Text, nullable=False)
    negative_prompt = Column(Text)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    num_inference_steps = Column(Integer, nullable=False)
    guidance_scale = Column(Float, nullable=False)
    seed = Column(Integer)
    scheduler = Column(String, nullable=False)
    model_name = Column(String)
    lora_scale = Column(Float)
    image_path = Column(String)  # Path to saved image
    generation_metadata = Column(Text)  # JSON string with generation metadata
    created_at = Column(String, nullable=False)

class UserPreferences(Base):
    """User preferences and settings table."""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, nullable=False)
    preference_key = Column(String, nullable=False)
    preference_value = Column(String, nullable=False)
    created_at = Column(String, nullable=False)
    updated_at = Column(String, nullable=False)

class APIKeys(Base):
    """API keys table for external access."""
    __tablename__ = "api_keys"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False)
    name = Column(String, nullable=False)
    key_hash = Column(String, nullable=False, unique=True)
    key_prefix = Column(String, nullable=False)
    last_used = Column(String)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(String, nullable=False)
    expires_at = Column(String)

class TaskQueue(Base):
    """Task queue tracking table."""
    __tablename__ = "task_queue"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String, unique=True, nullable=False)
    session_id = Column(String, nullable=False)
    task_type = Column(String, nullable=False)  # 'generation', 'status', etc.
    status = Column(String, nullable=False)  # 'pending', 'started', 'success', 'failure'
    request_data = Column(Text)  # JSON string with request parameters
    result_data = Column(Text)  # JSON string with result data
    error_message = Column(Text)
    created_at = Column(String, nullable=False)
    started_at = Column(String)
    completed_at = Column(String)
    priority = Column(Integer, default=0)  # Higher number = higher priority

# Database Models (Pydantic)
from pydantic import BaseModel
from typing import Optional, Dict, Any

class SessionData(BaseModel):
    """Session data model."""
    session_id: str
    session_uuid: str
    session_name: Optional[str] = None
    session_description: Optional[str] = None
    user_data: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    is_active: bool = True

class GenerationRecord(BaseModel):
    """Generation history record model."""
    id: Optional[int] = None
    session_id: str
    prompt: str
    negative_prompt: Optional[str] = None
    width: int
    height: int
    num_inference_steps: int
    guidance_scale: float
    seed: Optional[int] = None
    scheduler: str
    model_name: Optional[str] = None
    lora_scale: Optional[float] = None
    image_path: Optional[str] = None
    generation_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

class UserPreference(BaseModel):
    """User preference model."""
    id: Optional[int] = None
    session_id: str
    preference_key: str
    preference_value: str
    created_at: datetime
    updated_at: datetime

class TaskQueueRecord(BaseModel):
    """Task queue record model."""
    id: Optional[int] = None
    task_id: str
    session_id: str
    task_type: str
    status: str
    request_data: Optional[Dict[str, Any]] = None
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    priority: int = 0

# Database Operations
class DatabaseManager:
    """Database manager for handling all database operations."""
    
    def __init__(self):
        self.engine = None
        self.session_factory = None
    
    async def initialize(self):
        """Initialize database connection and create tables."""
        try:
            # Create database directory if it doesn't exist
            DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
            
            # Create async engine
            self.engine = create_async_engine(
                DATABASE_URL,
                echo=False,  # Set to True for SQL debugging
                future=True
            )
            
            # Create session factory
            self.session_factory = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Create tables
            await self.create_tables()
            
            logger.info(f"✅ Database initialized successfully at {DATABASE_PATH}")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            raise
    
    async def create_tables(self):
        """Create database tables if they don't exist."""
        try:
            # Create tables using SQLAlchemy
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            
            # Also create tables using raw SQL for better control
            async with aiosqlite.connect(DATABASE_PATH) as db:
                # User Sessions table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS user_sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL UNIQUE,
                        session_uuid TEXT NOT NULL UNIQUE,
                        session_name TEXT,
                        session_description TEXT,
                        user_data TEXT,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        expires_at TEXT NOT NULL,
                        is_active INTEGER NOT NULL DEFAULT 1
                    )
                """)
                
                # Generation History table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS generation_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        prompt TEXT NOT NULL,
                        negative_prompt TEXT,
                        width INTEGER NOT NULL,
                        height INTEGER NOT NULL,
                        num_inference_steps INTEGER NOT NULL,
                        guidance_scale REAL NOT NULL,
                        seed INTEGER,
                        scheduler TEXT NOT NULL,
                        model_name TEXT,
                        lora_scale REAL,
                        image_path TEXT,
                        generation_metadata TEXT,
                        created_at TEXT NOT NULL
                    )
                """)
                
                # User Preferences table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS user_preferences (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        preference_key TEXT NOT NULL,
                        preference_value TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                """)
                
                # Task Queue table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS task_queue (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        task_id TEXT NOT NULL UNIQUE,
                        session_id TEXT NOT NULL,
                        task_type TEXT NOT NULL,
                        status TEXT NOT NULL,
                        request_data TEXT,
                        result_data TEXT,
                        error_message TEXT,
                        created_at TEXT NOT NULL,
                        started_at TEXT,
                        completed_at TEXT,
                        priority INTEGER DEFAULT 0
                    )
                """)
                
                # API Keys table
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS api_keys (
                        id TEXT PRIMARY KEY,
                        user_id TEXT NOT NULL,
                        name TEXT NOT NULL,
                        key_hash TEXT NOT NULL UNIQUE,
                        key_prefix TEXT NOT NULL,
                        last_used TEXT,
                        is_active INTEGER NOT NULL DEFAULT 1,
                        created_at TEXT NOT NULL,
                        expires_at TEXT
                    )
                """)
                
                # Create indexes for better performance
                await db.execute("CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON user_sessions(session_id)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_sessions_session_uuid ON user_sessions(session_uuid)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_sessions_expires_at ON user_sessions(expires_at)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_api_keys_key_hash ON api_keys(key_hash)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_api_keys_user_id ON api_keys(user_id)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_sessions_is_active ON user_sessions(is_active)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_generation_session_id ON generation_history(session_id)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_generation_created_at ON generation_history(created_at)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_preferences_session_id ON user_preferences(session_id)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_preferences_key ON user_preferences(preference_key)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_task_queue_task_id ON task_queue(task_id)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_task_queue_session_id ON task_queue(session_id)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_task_queue_status ON task_queue(status)")
                await db.execute("CREATE INDEX IF NOT EXISTS idx_task_queue_priority ON task_queue(priority)")
                
                await db.commit()
                
            # Run database migrations for existing databases
            await self.migrate_database()
                
            logger.info("✅ Database tables created successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to create database tables: {e}")
            raise
    
    async def migrate_database(self):
        """Migrate existing database schema to support new features."""
        try:
            async with aiosqlite.connect(DATABASE_PATH) as db:
                # Check if new columns exist and add them if missing
                
                # Check for session_uuid column
                async with db.execute("PRAGMA table_info(user_sessions)") as cursor:
                    columns = await cursor.fetchall()
                    column_names = [col[1] for col in columns]
                
                # Add session_uuid column if missing
                if 'session_uuid' not in column_names:
                    logger.info("🔄 Adding session_uuid column to user_sessions table")
                    await db.execute("ALTER TABLE user_sessions ADD COLUMN session_uuid TEXT")
                    
                    # Populate existing sessions with UUIDs
                    async with db.execute("SELECT id, session_id FROM user_sessions WHERE session_uuid IS NULL") as cursor:
                        existing_sessions = await cursor.fetchall()
                        
                    for session_id, session_data in existing_sessions:
                        import uuid
                        new_uuid = str(uuid.uuid4())
                        await db.execute("""
                            UPDATE user_sessions SET session_uuid = ? WHERE id = ?
                        """, (new_uuid, session_id))
                
                # Add session_name column if missing
                if 'session_name' not in column_names:
                    logger.info("🔄 Adding session_name column to user_sessions table")
                    await db.execute("ALTER TABLE user_sessions ADD COLUMN session_name TEXT")
                
                # Add session_description column if missing
                if 'session_description' not in column_names:
                    logger.info("🔄 Adding session_description column to user_sessions table")
                    await db.execute("ALTER TABLE user_sessions ADD COLUMN session_description TEXT")
                
                await db.commit()
                logger.info("✅ Database migration completed")
                
        except Exception as e:
            logger.error(f"❌ Database migration failed: {e}")
            # Don't raise the exception to avoid breaking existing installations
    
    async def close(self):
        """Close database connections."""
        if self.engine:
            await self.engine.dispose()
            logger.info("✅ Database connections closed")

# Global database manager instance
db_manager = DatabaseManager()

# Session Management Functions
async def create_session(session_id: str, user_data: Optional[Dict[str, Any]] = None, 
                        expires_hours: int = 24, session_name: Optional[str] = None,
                        session_description: Optional[str] = None) -> SessionData:
    """Create a new user session with enhanced metadata."""
    import uuid
    
    now = datetime.utcnow()
    expires_at = now + timedelta(hours=expires_hours)
    session_uuid = str(uuid.uuid4())
    
    try:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            # Check if session_id already exists
            async with db.execute("""
                SELECT session_id FROM user_sessions WHERE session_id = ? OR session_uuid = ?
            """, (session_id, session_uuid)) as cursor:
                existing = await cursor.fetchone()
                
            if existing:
                # Generate new session_id if collision
                session_id = f"{session_id}-{int(now.timestamp())}"
                
            await db.execute("""
                INSERT INTO user_sessions (session_id, session_uuid, session_name, session_description, 
                                         user_data, created_at, updated_at, expires_at, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session_id,
                session_uuid,
                session_name,
                session_description,
                json.dumps(user_data) if user_data else None,
                now.isoformat(),
                now.isoformat(),
                expires_at.isoformat(),
                1
            ))
            await db.commit()
        
        return SessionData(
            session_id=session_id,
            session_uuid=session_uuid,
            session_name=session_name,
            session_description=session_description,
            user_data=user_data,
            created_at=now,
            updated_at=now,
            expires_at=expires_at,
            is_active=True
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to create session: {e}")
        raise

async def get_session(session_id: str) -> Optional[SessionData]:
    """Get session data by session ID or session UUID."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT session_id, session_uuid, session_name, session_description, user_data, 
                   created_at, updated_at, expires_at, is_active
            FROM user_sessions
            WHERE (session_id = ? OR session_uuid = ?) AND is_active = 1
        """, (session_id, session_id)) as cursor:
            row = await cursor.fetchone()
            
            if not row:
                return None
            
            return SessionData(
                session_id=row[0],
                session_uuid=row[1],
                session_name=row[2],
                session_description=row[3],
                user_data=json.loads(row[4]) if row[4] else None,
                created_at=datetime.fromisoformat(row[5]),
                updated_at=datetime.fromisoformat(row[6]),
                expires_at=datetime.fromisoformat(row[7]),
                is_active=bool(row[8])
            )

async def update_session(session_id: str, user_data: Optional[Dict[str, Any]] = None,
                        extend_expiry: bool = True) -> bool:
    """Update session data and optionally extend expiry."""
    now = datetime.utcnow()
    
    # Calculate new expiry time
    expires_at = now + timedelta(hours=24) if extend_expiry else None
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        if expires_at:
            await db.execute("""
                UPDATE user_sessions
                SET user_data = ?, updated_at = ?, expires_at = ?
                WHERE session_id = ? AND is_active = 1
            """, (
                json.dumps(user_data) if user_data else None,
                now.isoformat(),
                expires_at.isoformat(),
                session_id
            ))
        else:
            await db.execute("""
                UPDATE user_sessions
                SET user_data = ?, updated_at = ?
                WHERE session_id = ? AND is_active = 1
            """, (
                json.dumps(user_data) if user_data else None,
                now.isoformat(),
                session_id
            ))
        
        await db.commit()
        return True

async def delete_session(session_id: str) -> bool:
    """Delete a session (soft delete by setting is_active = 0)."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            UPDATE user_sessions
            SET is_active = 0, updated_at = ?
            WHERE session_id = ?
        """, (datetime.utcnow().isoformat(), session_id))
        await db.commit()
        return True

async def cleanup_expired_sessions() -> int:
    """Clean up expired sessions."""
    now = datetime.utcnow()
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            UPDATE user_sessions
            SET is_active = 0, updated_at = ?
            WHERE expires_at < ? AND is_active = 1
        """, (now.isoformat(), now.isoformat()))
        
        await db.commit()
        
        # Get count of cleaned up sessions
        async with db.execute("""
            SELECT changes()
        """) as cursor:
            count = (await cursor.fetchone())[0]
    
    logger.info(f"🧹 Cleaned up {count} expired sessions")
    return count

async def cleanup_orphaned_data() -> Dict[str, int]:
    """Clean up orphaned data (preferences and history without valid sessions)."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        result = {"preferences": 0, "history": 0, "tasks": 0}
        
        # Clean up orphaned preferences
        await db.execute("""
            DELETE FROM user_preferences 
            WHERE session_id NOT IN (
                SELECT session_id FROM user_sessions WHERE is_active = 1
            )
        """)
        
        async with db.execute("SELECT changes()") as cursor:
            result["preferences"] = (await cursor.fetchone())[0]
        
        # Clean up orphaned generation history
        await db.execute("""
            DELETE FROM generation_history 
            WHERE session_id NOT IN (
                SELECT session_id FROM user_sessions WHERE is_active = 1
            )
        """)
        
        async with db.execute("SELECT changes()") as cursor:
            result["history"] = (await cursor.fetchone())[0]
        
        # Clean up orphaned task queue records
        await db.execute("""
            DELETE FROM task_queue 
            WHERE session_id NOT IN (
                SELECT session_id FROM user_sessions WHERE is_active = 1
            )
        """)
        
        async with db.execute("SELECT changes()") as cursor:
            result["tasks"] = (await cursor.fetchone())[0]
        
        await db.commit()
    
    logger.info(f"🧹 Cleaned up orphaned data: {result}")
    return result

async def get_session_stats() -> Dict[str, Any]:
    """Get comprehensive session statistics."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        stats = {}
        
        # Active sessions count
        async with db.execute("""
            SELECT COUNT(*) FROM user_sessions WHERE is_active = 1
        """) as cursor:
            stats["active_sessions"] = (await cursor.fetchone())[0]
        
        # Expired sessions count
        async with db.execute("""
            SELECT COUNT(*) FROM user_sessions 
            WHERE is_active = 1 AND expires_at < ?
        """, (datetime.utcnow().isoformat(),)) as cursor:
            stats["expired_sessions"] = (await cursor.fetchone())[0]
        
        # Total sessions count
        async with db.execute("""
            SELECT COUNT(*) FROM user_sessions
        """) as cursor:
            stats["total_sessions"] = (await cursor.fetchone())[0]
        
        # Recent sessions (last 24 hours)
        async with db.execute("""
            SELECT COUNT(*) FROM user_sessions 
            WHERE created_at > ? AND is_active = 1
        """, ((datetime.utcnow() - timedelta(hours=24)).isoformat(),)) as cursor:
            stats["recent_sessions"] = (await cursor.fetchone())[0]
        
        # Generation history count
        async with db.execute("""
            SELECT COUNT(*) FROM generation_history
        """) as cursor:
            stats["total_generations"] = (await cursor.fetchone())[0]
        
        # Active preferences count
        async with db.execute("""
            SELECT COUNT(*) FROM user_preferences
        """) as cursor:
            stats["total_preferences"] = (await cursor.fetchone())[0]
    
    return stats

# Generation History Functions
async def save_generation_record(record: GenerationRecord) -> int:
    """Save a generation record to the database."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO generation_history (
                session_id, prompt, negative_prompt, width, height,
                num_inference_steps, guidance_scale, seed, scheduler,
                model_name, lora_scale, image_path, generation_metadata, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.session_id,
            record.prompt,
            record.negative_prompt,
            record.width,
            record.height,
            record.num_inference_steps,
            record.guidance_scale,
            record.seed,
            record.scheduler,
            record.model_name,
            record.lora_scale,
            record.image_path,
            json.dumps(record.generation_metadata) if record.generation_metadata else None,
            record.created_at.isoformat()
        ))
        
        await db.commit()
        return cursor.lastrowid

async def get_generation_history(session_id: str, limit: int = 50) -> List[GenerationRecord]:
    """Get generation history for a session."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT id, session_id, prompt, negative_prompt, width, height,
                   num_inference_steps, guidance_scale, seed, scheduler,
                   model_name, lora_scale, image_path, generation_metadata, created_at
            FROM generation_history
            WHERE session_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (session_id, limit)) as cursor:
            rows = await cursor.fetchall()
            
            records = []
            for row in rows:
                records.append(GenerationRecord(
                    id=row[0],
                    session_id=row[1],
                    prompt=row[2],
                    negative_prompt=row[3],
                    width=row[4],
                    height=row[5],
                    num_inference_steps=row[6],
                    guidance_scale=row[7],
                    seed=row[8],
                    scheduler=row[9],
                    model_name=row[10],
                    lora_scale=row[11],
                    image_path=row[12],
                    generation_metadata=json.loads(row[13]) if row[13] else None,
                    created_at=datetime.fromisoformat(row[14])
                ))
            
            return records

async def update_generation_image_path(session_id: str, image_path: str) -> bool:
    """Update the most recent generation record's image path for a session."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Find the most recent generation record without an image_path
        async with db.execute("""
            SELECT id FROM generation_history
            WHERE session_id = ? AND (image_path IS NULL OR image_path = '')
            ORDER BY created_at DESC
            LIMIT 1
        """, (session_id,)) as cursor:
            row = await cursor.fetchone()
            
            if row:
                # Update the record with the new image path
                await db.execute("""
                    UPDATE generation_history
                    SET image_path = ?
                    WHERE id = ?
                """, (image_path, row[0]))
                await db.commit()
                return True
            else:
                # If no record without image_path found, update the most recent one
                async with db.execute("""
                    SELECT id FROM generation_history
                    WHERE session_id = ?
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (session_id,)) as cursor:
                    row = await cursor.fetchone()
                    
                    if row:
                        await db.execute("""
                            UPDATE generation_history
                            SET image_path = ?
                            WHERE id = ?
                        """, (image_path, row[0]))
                        await db.commit()
                        return True
                
                return False

async def get_generation_by_image_path(session_id: str, image_path: str) -> Optional[GenerationRecord]:
    """Get generation record by image path."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT id, session_id, prompt, negative_prompt, width, height,
                   num_inference_steps, guidance_scale, seed, scheduler,
                   model_name, lora_scale, image_path, generation_metadata, created_at
            FROM generation_history
            WHERE session_id = ? AND image_path = ?
            ORDER BY created_at DESC
            LIMIT 1
        """, (session_id, image_path)) as cursor:
            row = await cursor.fetchone()
            
            if row:
                return GenerationRecord(
                    id=row[0],
                    session_id=row[1],
                    prompt=row[2],
                    negative_prompt=row[3],
                    width=row[4],
                    height=row[5],
                    num_inference_steps=row[6],
                    guidance_scale=row[7],
                    seed=row[8],
                    scheduler=row[9],
                    model_name=row[10],
                    lora_scale=row[11],
                    image_path=row[12],
                    generation_metadata=json.loads(row[13]) if row[13] else None,
                    created_at=datetime.fromisoformat(row[14])
                )
            
            return None

# User Preferences Functions
async def set_user_preference(session_id: str, key: str, value: str) -> bool:
    """Set a user preference."""
    now = datetime.utcnow()
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        # Check if preference exists
        async with db.execute("""
            SELECT id FROM user_preferences
            WHERE session_id = ? AND preference_key = ?
        """, (session_id, key)) as cursor:
            existing = await cursor.fetchone()
        
        if existing:
            # Update existing preference
            await db.execute("""
                UPDATE user_preferences
                SET preference_value = ?, updated_at = ?
                WHERE session_id = ? AND preference_key = ?
            """, (value, now.isoformat(), session_id, key))
        else:
            # Insert new preference
            await db.execute("""
                INSERT INTO user_preferences (session_id, preference_key, preference_value, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, key, value, now.isoformat(), now.isoformat()))
        
        await db.commit()
        return True

async def get_user_preference(session_id: str, key: str) -> Optional[str]:
    """Get a user preference value."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT preference_value FROM user_preferences
            WHERE session_id = ? AND preference_key = ?
        """, (session_id, key)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None

async def get_all_user_preferences(session_id: str) -> Dict[str, str]:
    """Get all user preferences for a session."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT preference_key, preference_value FROM user_preferences
            WHERE session_id = ?
        """, (session_id,)) as cursor:
            rows = await cursor.fetchall()
            return {row[0]: row[1] for row in rows}

# Task Queue Functions
async def create_task_record(record: TaskQueueRecord) -> int:
    """Create a new task record in the queue."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO task_queue (
                task_id, session_id, task_type, status, request_data,
                created_at, priority
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            record.task_id,
            record.session_id,
            record.task_type,
            record.status,
            json.dumps(record.request_data) if record.request_data else None,
            record.created_at.isoformat(),
            record.priority
        ))
        
        await db.commit()
        return cursor.lastrowid

async def update_task_status(task_id: str, status: str, 
                           result_data: Optional[Dict[str, Any]] = None,
                           error_message: Optional[str] = None) -> bool:
    """Update task status and result data."""
    now = datetime.utcnow()
    
    async with aiosqlite.connect(DATABASE_PATH) as db:
        if status == 'started':
            await db.execute("""
                UPDATE task_queue
                SET status = ?, started_at = ?
                WHERE task_id = ?
            """, (status, now.isoformat(), task_id))
        elif status in ['success', 'failure']:
            await db.execute("""
                UPDATE task_queue
                SET status = ?, result_data = ?, error_message = ?, completed_at = ?
                WHERE task_id = ?
            """, (
                status,
                json.dumps(result_data) if result_data else None,
                error_message,
                now.isoformat(),
                task_id
            ))
        else:
            await db.execute("""
                UPDATE task_queue
                SET status = ?
                WHERE task_id = ?
            """, (status, task_id))
        
        await db.commit()
        return True

async def get_task_record(task_id: str) -> Optional[TaskQueueRecord]:
    """Get a task record by task ID."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT id, task_id, session_id, task_type, status, request_data,
                   result_data, error_message, created_at, started_at, completed_at, priority
            FROM task_queue
            WHERE task_id = ?
        """, (task_id,)) as cursor:
            row = await cursor.fetchone()
            
            if row:
                return TaskQueueRecord(
                    id=row[0],
                    task_id=row[1],
                    session_id=row[2],
                    task_type=row[3],
                    status=row[4],
                    request_data=json.loads(row[5]) if row[5] else None,
                    result_data=json.loads(row[6]) if row[6] else None,
                    error_message=row[7],
                    created_at=datetime.fromisoformat(row[8]),
                    started_at=datetime.fromisoformat(row[9]) if row[9] else None,
                    completed_at=datetime.fromisoformat(row[10]) if row[10] else None,
                    priority=row[11]
                )
            
            return None

async def get_session_tasks(session_id: str, limit: int = 50) -> List[TaskQueueRecord]:
    """Get task records for a session."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT id, task_id, session_id, task_type, status, request_data,
                   result_data, error_message, created_at, started_at, completed_at, priority
            FROM task_queue
            WHERE session_id = ?
            ORDER BY created_at DESC, priority DESC
            LIMIT ?
        """, (session_id, limit)) as cursor:
            rows = await cursor.fetchall()
            
            records = []
            for row in rows:
                records.append(TaskQueueRecord(
                    id=row[0],
                    task_id=row[1],
                    session_id=row[2],
                    task_type=row[3],
                    status=row[4],
                    request_data=json.loads(row[5]) if row[5] else None,
                    result_data=json.loads(row[6]) if row[6] else None,
                    error_message=row[7],
                    created_at=datetime.fromisoformat(row[8]),
                    started_at=datetime.fromisoformat(row[9]) if row[9] else None,
                    completed_at=datetime.fromisoformat(row[10]) if row[10] else None,
                    priority=row[11]
                ))
            
            return records

async def get_queue_stats() -> Dict[str, int]:
    """Get queue statistics."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("""
            SELECT status, COUNT(*) FROM task_queue GROUP BY status
        """) as cursor:
            rows = await cursor.fetchall()
            
            stats = {row[0]: row[1] for row in rows}
            stats['total'] = sum(stats.values())
            
            return stats

# Initialize database on module import
async def initialize_database():
    """Initialize the database connection."""
    global async_session
    await db_manager.initialize()
    async_session = db_manager.session_factory

# API Key Validation Functions
async def validate_api_key(api_key: str) -> Optional[Dict[str, Any]]:
    """Validate an API key and return user info if valid."""
    if not api_key:
        return None
    
    try:
        # Hash the provided key
        import hashlib
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute("""
                SELECT id, user_id, name, key_prefix, last_used, is_active, created_at, expires_at
                FROM api_keys 
                WHERE key_hash = ? AND is_active = 1
            """, (key_hash,))
            
            row = await cursor.fetchone()
            if not row:
                return None
            
            # Check if key is expired
            if row[7]:  # expires_at
                expires_at = datetime.fromisoformat(row[7])
                if expires_at < datetime.utcnow():
                    return None
            
            # Update last used timestamp
            await db.execute("""
                UPDATE api_keys 
                SET last_used = ? 
                WHERE id = ?
            """, (datetime.utcnow().isoformat(), row[0]))
            await db.commit()
            
            return {
                "id": row[0],
                "user_id": row[1],
                "name": row[2],
                "key_prefix": row[3],
                "last_used": row[4],
                "created_at": row[6],
                "expires_at": row[7]
            }
            
    except Exception as e:
        logger.error(f"❌ Error validating API key: {e}")
        return None

async def create_api_key(user_id: str, name: str, expires_at: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    """Create a new API key for a user."""
    try:
        import secrets
        import hashlib
        
        # Generate a secure API key
        api_key = f"df_{secrets.token_urlsafe(32)}"
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        key_prefix = api_key[:8]
        
        # Generate unique ID
        key_id = secrets.token_urlsafe(16)
        
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute("""
                INSERT INTO api_keys (id, user_id, name, key_hash, key_prefix, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                key_id,
                user_id,
                name,
                key_hash,
                key_prefix,
                datetime.utcnow().isoformat(),
                expires_at.isoformat() if expires_at else None
            ))
            await db.commit()
            
            return {
                "id": key_id,
                "user_id": user_id,
                "name": name,
                "key": api_key,  # Only returned on creation
                "key_prefix": key_prefix,
                "created_at": datetime.utcnow().isoformat(),
                "expires_at": expires_at.isoformat() if expires_at else None
            }
            
    except Exception as e:
        logger.error(f"❌ Error creating API key: {e}")
        return None

async def revoke_api_key(key_id: str, user_id: str) -> bool:
    """Revoke an API key."""
    try:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute("""
                DELETE FROM api_keys 
                WHERE id = ? AND user_id = ?
            """, (key_id, user_id))
            await db.commit()
            
            return cursor.rowcount > 0
            
    except Exception as e:
        logger.error(f"❌ Error revoking API key: {e}")
        return False

async def get_user_api_keys(user_id: str) -> List[Dict[str, Any]]:
    """Get all API keys for a user."""
    try:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            cursor = await db.execute("""
                SELECT id, name, key_prefix, last_used, is_active, created_at, expires_at
                FROM api_keys 
                WHERE user_id = ?
                ORDER BY created_at DESC
            """, (user_id,))
            
            rows = await cursor.fetchall()
            return [
                {
                    "id": row[0],
                    "name": row[1],
                    "key_prefix": row[2],
                    "last_used": row[3],
                    "is_active": bool(row[4]),
                    "created_at": row[5],
                    "expires_at": row[6]
                }
                for row in rows
            ]
            
    except Exception as e:
        logger.error(f"❌ Error getting user API keys: {e}")
        return []

# Cleanup function
async def cleanup_database():
    """Clean up database connections."""
    await db_manager.close()

if __name__ == "__main__":
    # Test database initialization
    async def test_db():
        await initialize_database()
        print("✅ Database initialized successfully")
        
        # Test session creation
        session = await create_session("test-session-123", {"test": "data"})
        print(f"✅ Created session: {session.session_id}")
        
        # Test session retrieval
        retrieved = await get_session("test-session-123")
        print(f"✅ Retrieved session: {retrieved.user_data}")
        
        # Test cleanup
        await cleanup_database()
        print("✅ Database cleanup completed")
    
    asyncio.run(test_db())
