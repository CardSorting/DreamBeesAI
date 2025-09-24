#!/usr/bin/env python3
"""
In-Memory Task Storage
=====================

Provides in-memory storage for task records with thread-safe operations.
Used by the task queue system to track task status and results.
"""

import logging
import threading
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    """Task status enumeration."""
    PENDING = "pending"
    STARTED = "started"
    SUCCESS = "success"
    FAILURE = "failure"

@dataclass
class InMemoryTaskRecord:
    """In-memory task record."""
    task_id: str
    session_id: str
    task_type: str
    status: str
    request_data: Dict[str, Any] = field(default_factory=dict)
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None

class InMemoryTaskStorage:
    """Thread-safe in-memory task storage."""
    
    def __init__(self):
        self._tasks: Dict[str, InMemoryTaskRecord] = {}
        self._session_tasks: Dict[str, List[str]] = {}
        self._lock = threading.RLock()
        self._stats = {
            "total_created": 0,
            "total_completed": 0,
            "total_failed": 0,
            "by_status": {
                "pending": 0,
                "started": 0,
                "success": 0,
                "failure": 0
            }
        }
        
        logger.info("🚀 InMemoryTaskStorage initialized")
    
    def create_task_record(self, task_record: InMemoryTaskRecord) -> bool:
        """Create a new task record."""
        with self._lock:
            self._tasks[task_record.task_id] = task_record
            
            # Add to session tracking
            if task_record.session_id not in self._session_tasks:
                self._session_tasks[task_record.session_id] = []
            self._session_tasks[task_record.session_id].append(task_record.task_id)
            
            # Update statistics
            self._stats["total_created"] += 1
            self._stats["by_status"]["pending"] += 1
            
            logger.debug(f"📝 Created task record: {task_record.task_id}")
            return True
    
    def update_task_status(
        self, 
        task_id: str, 
        status: str, 
        result_data: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ) -> bool:
        """Update task status and data."""
        with self._lock:
            if task_id not in self._tasks:
                logger.warning(f"⚠️ Task {task_id} not found for status update")
                return False
            
            task = self._tasks[task_id]
            old_status = task.status
            
            # Update task
            task.status = status
            if result_data is not None:
                task.result_data = result_data
            if error_message is not None:
                task.error_message = error_message
            
            # Update timestamps
            current_time = time.time()
            if status == "started" and task.started_at is None:
                task.started_at = current_time
            elif status in ["success", "failure"] and task.completed_at is None:
                task.completed_at = current_time
            
            # Update statistics
            self._stats["by_status"][old_status] -= 1
            self._stats["by_status"][status] += 1
            
            if status == "success":
                self._stats["total_completed"] += 1
            elif status == "failure":
                self._stats["total_failed"] += 1
            
            logger.debug(f"📝 Updated task {task_id}: {old_status} -> {status}")
            return True
    
    def get_task_record(self, task_id: str) -> Optional[InMemoryTaskRecord]:
        """Get a task record by ID."""
        with self._lock:
            return self._tasks.get(task_id)
    
    def get_session_tasks(self, session_id: str) -> List[InMemoryTaskRecord]:
        """Get all tasks for a session."""
        with self._lock:
            task_ids = self._session_tasks.get(session_id, [])
            return [self._tasks[task_id] for task_id in task_ids if task_id in self._tasks]
    
    def get_tasks_by_status(self, status: str) -> List[InMemoryTaskRecord]:
        """Get all tasks with a specific status."""
        with self._lock:
            return [task for task in self._tasks.values() if task.status == status]
    
    def get_all_tasks(self) -> List[InMemoryTaskRecord]:
        """Get all task records."""
        with self._lock:
            return list(self._tasks.values())
    
    def delete_task(self, task_id: str) -> bool:
        """Delete a task record."""
        with self._lock:
            if task_id not in self._tasks:
                return False
            
            task = self._tasks[task_id]
            
            # Remove from session tracking
            if task.session_id in self._session_tasks:
                try:
                    self._session_tasks[task.session_id].remove(task_id)
                    if not self._session_tasks[task.session_id]:
                        del self._session_tasks[task.session_id]
                except ValueError:
                    pass
            
            # Update statistics
            self._stats["by_status"][task.status] -= 1
            
            # Remove task
            del self._tasks[task_id]
            
            logger.debug(f"🗑️ Deleted task record: {task_id}")
            return True
    
    def clear_session_tasks(self, session_id: str) -> int:
        """Clear all tasks for a session."""
        with self._lock:
            if session_id not in self._session_tasks:
                return 0
            
            task_ids = self._session_tasks[session_id]
            cleared_count = 0
            
            for task_id in task_ids:
                if self.delete_task(task_id):
                    cleared_count += 1
            
            del self._session_tasks[session_id]
            
            logger.info(f"🧹 Cleared {cleared_count} tasks for session {session_id}")
            return cleared_count
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics."""
        with self._lock:
            return {
                "total_tasks": len(self._tasks),
                "total_sessions": len(self._session_tasks),
                "by_status": self._stats["by_status"].copy(),
                "total_created": self._stats["total_created"],
                "total_completed": self._stats["total_completed"],
                "total_failed": self._stats["total_failed"],
                "success_rate": (
                    self._stats["total_completed"] / 
                    max(1, self._stats["total_completed"] + self._stats["total_failed"])
                ) * 100
            }
    
    def clear_all_tasks(self) -> int:
        """Clear all task records."""
        with self._lock:
            cleared_count = len(self._tasks)
            
            self._tasks.clear()
            self._session_tasks.clear()
            
            # Reset statistics
            self._stats = {
                "total_created": 0,
                "total_completed": 0,
                "total_failed": 0,
                "by_status": {
                    "pending": 0,
                    "started": 0,
                    "success": 0,
                    "failure": 0
                }
            }
            
            logger.info(f"🧹 Cleared all {cleared_count} task records")
            return cleared_count

# Global instance
_task_storage = InMemoryTaskStorage()

def get_task_storage() -> InMemoryTaskStorage:
    """Get the global task storage instance."""
    return _task_storage

# Convenience functions for backward compatibility
task_storage = _task_storage

def get_task_record(task_id: str) -> Optional[InMemoryTaskRecord]:
    """Get a task record by ID."""
    return task_storage.get_task_record(task_id)

def get_session_tasks(session_id: str) -> List[InMemoryTaskRecord]:
    """Get all tasks for a session."""
    return task_storage.get_session_tasks(session_id)

def clear_all_tasks() -> int:
    """Clear all task records."""
    return task_storage.clear_all_tasks()

def get_queue_stats() -> Dict[str, Any]:
    """Get queue statistics."""
    return task_storage.get_queue_stats()

# Export for compatibility
__all__ = [
    'InMemoryTaskRecord',
    'InMemoryTaskStorage', 
    'TaskStatus',
    'task_storage',
    'get_task_storage',
    'get_task_record',
    'get_session_tasks',
    'clear_all_tasks',
    'get_queue_stats'
]
