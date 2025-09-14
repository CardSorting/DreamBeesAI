#!/usr/bin/env python3
"""
Async Worker Coordinator for SDXL Model Processing
=================================================

This module provides a coordinator for managing multiple async workers
that process SDXL model chunks for pruning and quantization operations.
"""

import asyncio
import time
from typing import Dict, List, Optional, Callable, Any, AsyncGenerator
from dataclasses import dataclass, field
from enum import Enum
import logging
from abc import ABC, abstractmethod
import weakref

logger = logging.getLogger(__name__)


class WorkerType(Enum):
    """Types of workers available."""
    PRUNING = "pruning"
    QUANTIZATION = "quantization"
    VALIDATION = "validation"
    SAVING = "saving"


class WorkerStatus(Enum):
    """Worker status states."""
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    STOPPED = "stopped"


@dataclass
class WorkerConfig:
    """Configuration for a worker."""
    worker_type: WorkerType
    max_concurrent_tasks: int = 2
    timeout_seconds: float = 300.0
    retry_attempts: int = 3
    priority: int = 0  # Lower number = higher priority
    enabled: bool = True


@dataclass
class Task:
    """Represents a task to be processed by a worker."""
    task_id: str
    worker_type: WorkerType
    data: Any
    priority: int = 0
    created_at: float = field(default_factory=time.time)
    timeout: float = 300.0
    retry_count: int = 0
    max_retries: int = 3
    callback: Optional[Callable] = None


@dataclass
class TaskResult:
    """Result of a task execution."""
    task_id: str
    success: bool
    result: Any = None
    error: Optional[Exception] = None
    processing_time: float = 0.0
    worker_id: str = ""


@dataclass
class WorkerStats:
    """Statistics for a worker."""
    tasks_completed: int = 0
    tasks_failed: int = 0
    total_processing_time: float = 0.0
    avg_processing_time: float = 0.0
    current_tasks: int = 0
    status: WorkerStatus = WorkerStatus.IDLE
    last_activity: float = field(default_factory=time.time)


class AsyncWorker(ABC):
    """Abstract base class for async workers."""
    
    def __init__(self, worker_id: str, config: WorkerConfig):
        self.worker_id = worker_id
        self.config = config
        self.status = WorkerStatus.IDLE
        self.stats = WorkerStats()
        self._task_queue = asyncio.Queue()
        self._running = False
        self._current_tasks: Dict[str, asyncio.Task] = {}
        self._shutdown_event = asyncio.Event()
        
        logger.info(f"Created {config.worker_type.value} worker: {worker_id}")
    
    async def start(self):
        """Start the worker."""
        if self._running:
            return
        
        self._running = True
        self.status = WorkerStatus.IDLE
        self._shutdown_event.clear()
        
        # Start the main worker loop
        asyncio.create_task(self._worker_loop())
        
        logger.info(f"Started worker: {self.worker_id}")
    
    async def stop(self):
        """Stop the worker gracefully."""
        if not self._running:
            return
        
        logger.info(f"Stopping worker: {self.worker_id}")
        
        self._running = False
        self._shutdown_event.set()
        
        # Wait for current tasks to complete
        if self._current_tasks:
            await asyncio.gather(*self._current_tasks.values(), return_exceptions=True)
        
        self.status = WorkerStatus.STOPPED
        logger.info(f"Stopped worker: {self.worker_id}")
    
    async def submit_task(self, task: Task) -> str:
        """Submit a task to the worker."""
        if not self._running:
            raise RuntimeError(f"Worker {self.worker_id} is not running")
        
        if self.config.worker_type != task.worker_type:
            raise ValueError(f"Task type {task.worker_type} doesn't match worker type {self.config.worker_type}")
        
        await self._task_queue.put(task)
        logger.debug(f"Submitted task {task.task_id} to worker {self.worker_id}")
        
        return task.task_id
    
    async def _worker_loop(self):
        """Main worker loop."""
        while self._running and not self._shutdown_event.is_set():
            try:
                # Get next task with timeout
                task = await asyncio.wait_for(
                    self._task_queue.get(), 
                    timeout=1.0
                )
                
                if task is None:
                    continue
                
                # Check if we can accept more tasks
                if len(self._current_tasks) >= self.config.max_concurrent_tasks:
                    # Put task back and wait
                    await self._task_queue.put(task)
                    await asyncio.sleep(0.1)
                    continue
                
                # Process task
                asyncio.create_task(self._process_task(task))
                
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Worker {self.worker_id} error in main loop: {e}")
                await asyncio.sleep(1.0)
    
    async def _process_task(self, task: Task):
        """Process a single task."""
        start_time = time.time()
        self.status = WorkerStatus.BUSY
        self.stats.current_tasks += 1
        
        # Create task tracking
        task_future = asyncio.create_task(self._execute_task(task))
        self._current_tasks[task.task_id] = task_future
        
        try:
            # Wait for task completion with timeout
            result = await asyncio.wait_for(task_future, timeout=task.timeout)
            
            # Update statistics
            processing_time = time.time() - start_time
            self.stats.tasks_completed += 1
            self.stats.total_processing_time += processing_time
            self.stats.avg_processing_time = (
                self.stats.total_processing_time / self.stats.tasks_completed
            )
            
            logger.debug(f"Task {task.task_id} completed in {processing_time:.2f}s")
            
            # Call callback if provided
            if task.callback:
                try:
                    await task.callback(result)
                except Exception as e:
                    logger.error(f"Callback error for task {task.task_id}: {e}")
        
        except asyncio.TimeoutError:
            logger.warning(f"Task {task.task_id} timed out after {task.timeout}s")
            self.stats.tasks_failed += 1
            
            # Retry if possible
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                logger.info(f"Retrying task {task.task_id} (attempt {task.retry_count})")
                await self.submit_task(task)
        
        except Exception as e:
            logger.error(f"Task {task.task_id} failed: {e}")
            self.stats.tasks_failed += 1
        
        finally:
            # Cleanup
            self._current_tasks.pop(task.task_id, None)
            self.stats.current_tasks -= 1
            self.stats.last_activity = time.time()
            
            if self.stats.current_tasks == 0:
                self.status = WorkerStatus.IDLE
    
    @abstractmethod
    async def _execute_task(self, task: Task) -> TaskResult:
        """Execute the actual task. Must be implemented by subclasses."""
        pass
    
    def get_stats(self) -> WorkerStats:
        """Get worker statistics."""
        return self.stats
    
    def is_healthy(self) -> bool:
        """Check if worker is healthy."""
        if not self._running:
            return False
        
        # Check if worker has been idle too long (potential deadlock)
        if (self.status == WorkerStatus.IDLE and 
            time.time() - self.stats.last_activity > 300):  # 5 minutes
            return False
        
        # Check failure rate
        total_tasks = self.stats.tasks_completed + self.stats.tasks_failed
        if total_tasks > 10:
            failure_rate = self.stats.tasks_failed / total_tasks
            if failure_rate > 0.5:  # More than 50% failure rate
                return False
        
        return True


class AsyncWorkerCoordinator:
    """Coordinates multiple async workers for model processing."""
    
    def __init__(self):
        self.workers: Dict[str, AsyncWorker] = {}
        self.worker_configs: Dict[WorkerType, WorkerConfig] = {}
        self._running = False
        self._shutdown_event = asyncio.Event()
        self._health_check_task: Optional[asyncio.Task] = None
        
        logger.info("AsyncWorkerCoordinator initialized")
    
    def register_worker_config(self, config: WorkerConfig):
        """Register a worker configuration."""
        self.worker_configs[config.worker_type] = config
        logger.info(f"Registered worker config for {config.worker_type.value}")
    
    async def create_worker(self, worker_type: WorkerType, worker_id: Optional[str] = None) -> str:
        """Create a new worker of the specified type."""
        if worker_type not in self.worker_configs:
            raise ValueError(f"No configuration found for worker type {worker_type}")
        
        config = self.worker_configs[worker_type]
        
        if worker_id is None:
            worker_id = f"{worker_type.value}_{len(self.workers)}"
        
        # Create worker instance based on type
        if worker_type == WorkerType.PRUNING:
            from async_pruning_worker import AsyncPruningWorker
            worker = AsyncPruningWorker(worker_id, config)
        elif worker_type == WorkerType.QUANTIZATION:
            from async_quantization_worker import AsyncQuantizationWorker
            worker = AsyncQuantizationWorker(worker_id, config)
        elif worker_type == WorkerType.VALIDATION:
            from async_validation_worker import AsyncValidationWorker
            worker = AsyncValidationWorker(worker_id, config)
        elif worker_type == WorkerType.SAVING:
            from async_saving_worker import AsyncSavingWorker
            worker = AsyncSavingWorker(worker_id, config)
        else:
            raise ValueError(f"Unknown worker type: {worker_type}")
        
        self.workers[worker_id] = worker
        logger.info(f"Created worker: {worker_id} ({worker_type.value})")
        
        return worker_id
    
    async def start_worker(self, worker_id: str):
        """Start a specific worker."""
        if worker_id not in self.workers:
            raise ValueError(f"Worker {worker_id} not found")
        
        await self.workers[worker_id].start()
        logger.info(f"Started worker: {worker_id}")
    
    async def stop_worker(self, worker_id: str):
        """Stop a specific worker."""
        if worker_id not in self.workers:
            raise ValueError(f"Worker {worker_id} not found")
        
        await self.workers[worker_id].stop()
        logger.info(f"Stopped worker: {worker_id}")
    
    async def start_all_workers(self):
        """Start all registered workers."""
        self._running = True
        self._shutdown_event.clear()
        
        # Start all workers
        for worker in self.workers.values():
            await worker.start()
        
        # Start health check
        self._health_check_task = asyncio.create_task(self._health_check_loop())
        
        logger.info(f"Started all {len(self.workers)} workers")
    
    async def stop_all_workers(self):
        """Stop all workers gracefully."""
        if not self._running:
            return
        
        logger.info("Stopping all workers...")
        
        self._running = False
        self._shutdown_event.set()
        
        # Stop health check
        if self._health_check_task:
            self._health_check_task.cancel()
            try:
                await self._health_check_task
            except asyncio.CancelledError:
                pass
        
        # Stop all workers
        stop_tasks = [worker.stop() for worker in self.workers.values()]
        await asyncio.gather(*stop_tasks, return_exceptions=True)
        
        logger.info("All workers stopped")
    
    async def submit_task(self, task: Task) -> str:
        """Submit a task to the appropriate worker."""
        # Find available worker of the correct type
        available_workers = [
            worker_id for worker_id, worker in self.workers.items()
            if (worker.config.worker_type == task.worker_type and 
                worker.status == WorkerStatus.IDLE and
                worker.stats.current_tasks < worker.config.max_concurrent_tasks)
        ]
        
        if not available_workers:
            # If no idle workers, find the least busy one
            busy_workers = [
                (worker_id, worker.stats.current_tasks)
                for worker_id, worker in self.workers.items()
                if worker.config.worker_type == task.worker_type
            ]
            
            if busy_workers:
                # Sort by current task count and priority
                busy_workers.sort(key=lambda x: (x[1], self.workers[x[0]].config.priority))
                worker_id = busy_workers[0][0]
            else:
                raise RuntimeError(f"No workers available for task type {task.worker_type}")
        else:
            # Choose worker with highest priority (lowest number)
            worker_id = min(available_workers, 
                          key=lambda w: self.workers[w].config.priority)
        
        return await self.workers[worker_id].submit_task(task)
    
    async def submit_batch_tasks(self, tasks: List[Task]) -> List[str]:
        """Submit multiple tasks."""
        task_ids = []
        for task in tasks:
            task_id = await self.submit_task(task)
            task_ids.append(task_id)
        return task_ids
    
    async def _health_check_loop(self):
        """Health check loop for all workers."""
        while self._running and not self._shutdown_event.is_set():
            try:
                unhealthy_workers = []
                
                for worker_id, worker in self.workers.items():
                    if not worker.is_healthy():
                        unhealthy_workers.append(worker_id)
                
                if unhealthy_workers:
                    logger.warning(f"Unhealthy workers detected: {unhealthy_workers}")
                    # Could implement restart logic here
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Health check error: {e}")
                await asyncio.sleep(30)
    
    def get_worker_stats(self, worker_id: str) -> Optional[WorkerStats]:
        """Get statistics for a specific worker."""
        if worker_id in self.workers:
            return self.workers[worker_id].get_stats()
        return None
    
    def get_all_worker_stats(self) -> Dict[str, WorkerStats]:
        """Get statistics for all workers."""
        return {worker_id: worker.get_stats() for worker_id, worker in self.workers.items()}
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get overall system statistics."""
        all_stats = self.get_all_worker_stats()
        
        total_tasks_completed = sum(stats.tasks_completed for stats in all_stats.values())
        total_tasks_failed = sum(stats.tasks_failed for stats in all_stats.values())
        total_processing_time = sum(stats.total_processing_time for stats in all_stats.values())
        
        return {
            'total_workers': len(self.workers),
            'running_workers': sum(1 for worker in self.workers.values() if worker._running),
            'total_tasks_completed': total_tasks_completed,
            'total_tasks_failed': total_tasks_failed,
            'total_processing_time': total_processing_time,
            'avg_processing_time': total_processing_time / max(total_tasks_completed, 1),
            'success_rate': total_tasks_completed / max(total_tasks_completed + total_tasks_failed, 1),
            'worker_stats': all_stats
        }
    
    def list_workers(self) -> List[str]:
        """List all worker IDs."""
        return list(self.workers.keys())
    
    def get_worker_by_type(self, worker_type: WorkerType) -> List[str]:
        """Get all workers of a specific type."""
        return [
            worker_id for worker_id, worker in self.workers.items()
            if worker.config.worker_type == worker_type
        ]


# Example usage
async def example_usage():
    """Example of how to use the AsyncWorkerCoordinator."""
    
    # Create coordinator
    coordinator = AsyncWorkerCoordinator()
    
    # Register worker configurations
    coordinator.register_worker_config(WorkerConfig(
        worker_type=WorkerType.PRUNING,
        max_concurrent_tasks=2,
        priority=1
    ))
    
    coordinator.register_worker_config(WorkerConfig(
        worker_type=WorkerType.QUANTIZATION,
        max_concurrent_tasks=1,
        priority=2
    ))
    
    try:
        # Create workers
        pruning_worker_id = await coordinator.create_worker(WorkerType.PRUNING)
        quant_worker_id = await coordinator.create_worker(WorkerType.QUANTIZATION)
        
        # Start all workers
        await coordinator.start_all_workers()
        
        # Submit some example tasks
        tasks = [
            Task(
                task_id=f"prune_task_{i}",
                worker_type=WorkerType.PRUNING,
                data={"chunk_id": i, "sparsity": 0.1}
            )
            for i in range(5)
        ]
        
        task_ids = await coordinator.submit_batch_tasks(tasks)
        print(f"Submitted {len(task_ids)} tasks")
        
        # Wait a bit and check stats
        await asyncio.sleep(2)
        stats = coordinator.get_system_stats()
        print(f"System stats: {stats}")
        
    finally:
        # Clean shutdown
        await coordinator.stop_all_workers()


if __name__ == "__main__":
    asyncio.run(example_usage())
