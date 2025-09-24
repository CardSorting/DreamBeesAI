#!/usr/bin/env python3
"""
In-Memory Task Storage for DreamFast
===================================

Simple in-memory storage for task queue records to replace SQLite storage.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import threading

@dataclass
class InMemoryTaskRecord:
    """In-memory task record."""
    task_id: str
    session_id: str
    task_type: str
    status: str
    request_data: Dict[str, Any]
    result_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    priority: int = 0

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()

class InMemoryTaskStorage:
    """Thread-safe in-memory task storage."""
    
    def __init__(self):
        self._tasks: Dict[str, InMemoryTaskRecord] = {}
        self._lock = threading.RLock()
    
    def create_task_record(self, task_record: InMemoryTaskRecord) -> str:
        """Create a new task record."""
        with self._lock:
            self._tasks[task_record.task_id] = task_record
            return task_record.task_id
    
    def get_task_record(self, task_id: str) -> Optional[InMemoryTaskRecord]:
        """Get a task record by ID."""
        with self._lock:
            return self._tasks.get(task_id)
    
    def update_task_status(self, task_id: str, status: str, result_data: Optional[Dict[str, Any]] = None, error_message: Optional[str] = None) -> bool:
        """Update task status and result data."""
        with self._lock:
            if task_id not in self._tasks:
                return False
            
            task = self._tasks[task_id]
            task.status = status
            
            if status == 'started' and task.started_at is None:
                task.started_at = datetime.utcnow()
            elif status in ['success', 'failure'] and task.completed_at is None:
                task.completed_at = datetime.utcnow()
            
            if result_data is not None:
                task.result_data = result_data
            
            if error_message is not None:
                task.error_message = error_message
            
            return True
    
    def get_session_tasks(self, session_id: str, limit: int = 20) -> List[InMemoryTaskRecord]:
        """Get tasks for a specific session."""
        with self._lock:
            session_tasks = [
                task for task in self._tasks.values()
                if task.session_id == session_id
            ]
            # Sort by created_at descending
            session_tasks.sort(key=lambda x: x.created_at, reverse=True)
            return session_tasks[:limit]
    
    def get_queue_stats(self) -> Dict[str, int]:
        """Get queue statistics."""
        with self._lock:
            stats = {
                'pending': 0,
                'started': 0,
                'success': 0,
                'failure': 0,
                'total': len(self._tasks)
            }
            
            for task in self._tasks.values():
                if task.status in stats:
                    stats[task.status] += 1
            
            return stats
    
    def get_all_tasks(self) -> List[InMemoryTaskRecord]:
        """Get all tasks."""
        with self._lock:
            return list(self._tasks.values())
    
    def delete_task(self, task_id: str) -> bool:
        """Delete a task record."""
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                return True
            return False
    
    def clear_all_tasks(self) -> int:
        """Clear all tasks and return count."""
        with self._lock:
            count = len(self._tasks)
            self._tasks.clear()
            return count

# Global instance
task_storage = InMemoryTaskStorage()

# Async wrapper functions to maintain compatibility
async def create_task_record(task_record: InMemoryTaskRecord) -> str:
    """Async wrapper for create_task_record."""
    return task_storage.create_task_record(task_record)

async def get_task_record(task_id: str) -> Optional[InMemoryTaskRecord]:
    """Async wrapper for get_task_record."""
    return task_storage.get_task_record(task_id)

async def update_task_status(task_id: str, status: str, result_data: Optional[Dict[str, Any]] = None, error_message: Optional[str] = None) -> bool:
    """Async wrapper for update_task_status."""
    return task_storage.update_task_status(task_id, status, result_data, error_message)

async def get_session_tasks(session_id: str, limit: int = 20) -> List[InMemoryTaskRecord]:
    """Async wrapper for get_session_tasks."""
    return task_storage.get_session_tasks(session_id, limit)

async def get_queue_stats() -> Dict[str, int]:
    """Async wrapper for get_queue_stats."""
    return task_storage.get_queue_stats()

async def delete_task(task_id: str) -> bool:
    """Async wrapper for delete_task."""
    return task_storage.delete_task(task_id)

async def clear_all_tasks() -> int:
    """Async wrapper for clear_all_tasks."""
    return task_storage.clear_all_tasks()
