#!/usr/bin/env python3
"""
TaskScheduler - Intelligent Task Prioritization
===============================================

Provides intelligent task scheduling with priority management,
batching, and resource optimization to maximize throughput.
"""

import logging
import threading
import time
import heapq
from typing import Any, Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

class TaskPriority(Enum):
    """Task priority levels."""
    CRITICAL = 0  # Highest priority
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4  # Lowest priority

class TaskType(Enum):
    """Task type enumeration."""
    IMAGE_GENERATION = "image_generation"
    MODEL_SWITCH = "model_switch"
    MODEL_LOAD = "model_load"
    CLEANUP = "cleanup"

@dataclass
class ScheduledTask:
    """A task with scheduling information."""
    task_id: str
    task_type: TaskType
    priority: TaskPriority
    function: Callable
    args: tuple
    kwargs: dict
    session_id: str
    created_at: float
    scheduled_for: float = 0.0
    retries: int = 0
    max_retries: int = 3
    timeout: float = 600.0
    resource_requirements: Dict[str, Any] = field(default_factory=dict)
    
    def __lt__(self, other):
        """Enable priority queue comparison."""
        # First by priority (lower number = higher priority)
        if self.priority.value != other.priority.value:
            return self.priority.value < other.priority.value
        # Then by scheduled time (earlier = higher priority)
        if self.scheduled_for != other.scheduled_for:
            return self.scheduled_for < other.scheduled_for
        # Finally by creation time (older = higher priority)
        return self.created_at < other.created_at

@dataclass
class TaskSchedulerConfig:
    """Configuration for the TaskScheduler."""
    max_queue_size: int = 1000
    enable_batching: bool = True
    batch_size: int = 4
    batch_timeout: float = 0.1  # 100ms
    enable_resource_optimization: bool = True
    enable_load_balancing: bool = True
    priority_boost_threshold: float = 60.0  # Boost priority after 60s
    enable_task_deduplication: bool = True

class TaskScheduler:
    """
    Intelligent task scheduler with advanced features.
    
    Features:
    - Priority-based scheduling
    - Task batching for efficiency
    - Resource optimization
    - Load balancing
    - Task deduplication
    - Priority boosting for old tasks
    """
    
    def __init__(self, config: Optional[TaskSchedulerConfig] = None):
        self.config = config or TaskSchedulerConfig()
        self._priority_queue: List[ScheduledTask] = []
        self._queue_lock = threading.RLock()
        self._task_registry: Dict[str, ScheduledTask] = {}
        self._session_tasks: Dict[str, List[str]] = defaultdict(list)
        self._type_queues: Dict[TaskType, deque] = defaultdict(deque)
        self._resource_usage: Dict[str, int] = defaultdict(int)
        self._last_priority_boost = time.time()
        self._stats = {
            "total_scheduled": 0,
            "total_completed": 0,
            "total_failed": 0,
            "average_wait_time": 0.0,
            "queue_depth_by_type": defaultdict(int),
            "priority_distribution": defaultdict(int)
        }
        
        logger.info(f"🚀 TaskScheduler initialized with max queue size {self.config.max_queue_size}")
    
    def schedule_task(
        self,
        task_id: str,
        task_type: TaskType,
        function: Callable,
        session_id: str,
        priority: TaskPriority = TaskPriority.NORMAL,
        *args,
        **kwargs
    ) -> bool:
        """
        Schedule a task for execution.
        
        Args:
            task_id: Unique task identifier
            task_type: Type of task
            function: Function to execute
            session_id: Session identifier
            priority: Task priority
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            True if scheduled successfully, False otherwise
        """
        with self._queue_lock:
            # Check queue size limit
            if len(self._priority_queue) >= self.config.max_queue_size:
                logger.warning(f"⚠️ Task queue full, rejecting task {task_id}")
                return False
            
            # Check for duplicate tasks
            if self.config.enable_task_deduplication and task_id in self._task_registry:
                logger.debug(f"🔄 Duplicate task {task_id} detected, updating priority")
                existing_task = self._task_registry[task_id]
                existing_task.priority = priority
                existing_task.scheduled_for = time.time()
                heapq.heapify(self._priority_queue)
                return True
            
            # Create scheduled task
            current_time = time.time()
            task = ScheduledTask(
                task_id=task_id,
                task_type=task_type,
                priority=priority,
                function=function,
                args=args,
                kwargs=kwargs,
                session_id=session_id,
                created_at=current_time,
                scheduled_for=current_time,
                max_retries=kwargs.get('max_retries', 3),
                timeout=kwargs.get('timeout', 600.0),
                resource_requirements=self._estimate_resource_requirements(task_type, kwargs)
            )
            
            # Add to priority queue
            heapq.heappush(self._priority_queue, task)
            self._task_registry[task_id] = task
            self._session_tasks[session_id].append(task_id)
            self._type_queues[task_type].append(task_id)
            
            # Update statistics
            self._stats["total_scheduled"] += 1
            self._stats["queue_depth_by_type"][task_type] += 1
            self._stats["priority_distribution"][priority] += 1
            
            logger.debug(f"📅 Scheduled task {task_id} with priority {priority.name}")
            return True
    
    def get_next_task(self) -> Optional[ScheduledTask]:
        """
        Get the next task to execute.
        
        Returns:
            Next scheduled task or None if queue is empty
        """
        with self._queue_lock:
            # Boost priority for old tasks
            self._boost_old_tasks()
            
            if not self._priority_queue:
                return None
            
            # Get highest priority task
            task = heapq.heappop(self._priority_queue)
            
            # Remove from registries
            if task.task_id in self._task_registry:
                del self._task_registry[task.task_id]
            
            if task.session_id in self._session_tasks:
                try:
                    self._session_tasks[task.session_id].remove(task.task_id)
                except ValueError:
                    pass
            
            if task.task_type in self._type_queues:
                try:
                    self._type_queues[task.task_type].remove(task.task_id)
                except ValueError:
                    pass
            
            # Update statistics
            self._stats["queue_depth_by_type"][task.task_type] -= 1
            self._stats["priority_distribution"][task.priority] -= 1
            
            return task
    
    def get_batch_tasks(self, max_size: Optional[int] = None) -> List[ScheduledTask]:
        """
        Get a batch of tasks for efficient processing.
        
        Args:
            max_size: Maximum batch size (defaults to config.batch_size)
            
        Returns:
            List of tasks to process in batch
        """
        if not self.config.enable_batching:
            task = self.get_next_task()
            return [task] if task else []
        
        batch_size = max_size or self.config.batch_size
        batch = []
        
        with self._queue_lock:
            start_time = time.time()
            
            while len(batch) < batch_size:
                # Check timeout
                if time.time() - start_time > self.config.batch_timeout:
                    break
                
                task = self.get_next_task()
                if not task:
                    break
                
                batch.append(task)
        
        if batch:
            logger.debug(f"📦 Batched {len(batch)} tasks for processing")
        
        return batch
    
    def _boost_old_tasks(self):
        """Boost priority of tasks that have been waiting too long."""
        current_time = time.time()
        if current_time - self._last_priority_boost < 10.0:  # Check every 10s
            return
        
        self._last_priority_boost = current_time
        
        boosted_count = 0
        for task in self._priority_queue:
            if current_time - task.created_at > self.config.priority_boost_threshold:
                # Boost priority by one level
                if task.priority != TaskPriority.CRITICAL:
                    old_priority = task.priority
                    new_priority = TaskPriority(max(0, task.priority.value - 1))
                    task.priority = new_priority
                    task.scheduled_for = current_time
                    boosted_count += 1
                    
                    logger.debug(f"⬆️ Boosted task {task.task_id} from {old_priority.name} to {new_priority.name}")
        
        if boosted_count > 0:
            # Re-heapify the queue
            heapq.heapify(self._priority_queue)
            logger.info(f"⬆️ Priority boosted for {boosted_count} old tasks")
    
    def _estimate_resource_requirements(self, task_type: TaskType, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate resource requirements for a task."""
        requirements = {
            "cpu_intensive": False,
            "memory_mb": 0,
            "gpu_required": False,
            "estimated_duration": 0.0
        }
        
        if task_type == TaskType.IMAGE_GENERATION:
            requirements.update({
                "cpu_intensive": True,
                "memory_mb": 4000,  # ~4GB for SDXL
                "gpu_required": True,
                "estimated_duration": 30.0  # ~30s for 20 steps
            })
        elif task_type == TaskType.MODEL_LOAD:
            requirements.update({
                "cpu_intensive": True,
                "memory_mb": 6000,  # ~6GB for model loading
                "gpu_required": True,
                "estimated_duration": 10.0
            })
        elif task_type == TaskType.MODEL_SWITCH:
            requirements.update({
                "cpu_intensive": False,
                "memory_mb": 1000,
                "gpu_required": False,
                "estimated_duration": 2.0
            })
        elif task_type == TaskType.CLEANUP:
            requirements.update({
                "cpu_intensive": False,
                "memory_mb": 0,
                "gpu_required": False,
                "estimated_duration": 1.0
            })
        
        return requirements
    
    def cancel_task(self, task_id: str) -> bool:
        """Cancel a scheduled task."""
        with self._queue_lock:
            if task_id not in self._task_registry:
                return False
            
            task = self._task_registry[task_id]
            
            # Remove from priority queue
            try:
                self._priority_queue.remove(task)
                heapq.heapify(self._priority_queue)
            except ValueError:
                pass
            
            # Remove from registries
            del self._task_registry[task_id]
            
            if task.session_id in self._session_tasks:
                try:
                    self._session_tasks[task.session_id].remove(task_id)
                except ValueError:
                    pass
            
            if task.task_type in self._type_queues:
                try:
                    self._type_queues[task.task_type].remove(task_id)
                except ValueError:
                    pass
            
            # Update statistics
            self._stats["queue_depth_by_type"][task.task_type] -= 1
            self._stats["priority_distribution"][task.priority] -= 1
            
            logger.info(f"❌ Cancelled task {task_id}")
            return True
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics."""
        with self._queue_lock:
            current_time = time.time()
            queue_depth = len(self._priority_queue)
            
            # Calculate average wait time
            if queue_depth > 0:
                total_wait = sum(current_time - task.created_at for task in self._priority_queue)
                avg_wait = total_wait / queue_depth
            else:
                avg_wait = 0.0
            
            return {
                "queue_depth": queue_depth,
                "queue_depth_by_type": dict(self._stats["queue_depth_by_type"]),
                "priority_distribution": dict(self._stats["priority_distribution"]),
                "total_scheduled": self._stats["total_scheduled"],
                "total_completed": self._stats["total_completed"],
                "total_failed": self._stats["total_failed"],
                "average_wait_time": avg_wait,
                "active_sessions": len(self._session_tasks)
            }
    
    def get_session_tasks(self, session_id: str) -> List[str]:
        """Get all tasks for a session."""
        with self._queue_lock:
            return self._session_tasks.get(session_id, []).copy()
    
    def clear_session_tasks(self, session_id: str) -> int:
        """Clear all tasks for a session."""
        with self._queue_lock:
            if session_id not in self._session_tasks:
                return 0
            
            cancelled_count = 0
            for task_id in self._session_tasks[session_id]:
                if self.cancel_task(task_id):
                    cancelled_count += 1
            
            del self._session_tasks[session_id]
            return cancelled_count
    
    def clear_all_tasks(self) -> int:
        """Clear all scheduled tasks."""
        with self._queue_lock:
            cancelled_count = len(self._priority_queue)
            
            self._priority_queue.clear()
            self._task_registry.clear()
            self._session_tasks.clear()
            self._type_queues.clear()
            
            # Reset statistics
            self._stats["queue_depth_by_type"].clear()
            self._stats["priority_distribution"].clear()
            
            logger.info(f"🧹 Cleared {cancelled_count} scheduled tasks")
            return cancelled_count

# Global instance
_task_scheduler: Optional[TaskScheduler] = None

def get_task_scheduler() -> TaskScheduler:
    """Get the global TaskScheduler instance."""
    global _task_scheduler
    if _task_scheduler is None:
        _task_scheduler = TaskScheduler()
    return _task_scheduler
