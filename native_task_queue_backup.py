#!/usr/bin/env python3
"""
Native Task Queue for DreamFast
===============================

A simple, native task queue system to replace Huey for background task processing.
Uses Python's built-in queue.Queue and asyncio for task management.
"""

import asyncio
import logging
import queue
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass
from enum import Enum

from inmemory_task_storage import task_storage, InMemoryTaskRecord

# Set up logging
logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    """Task status enumeration."""
    PENDING = "pending"
    STARTED = "started"
    SUCCESS = "success"
    FAILURE = "failure"

@dataclass
class Task:
    """Task definition for the native queue."""
    task_id: str
    session_id: str
    task_type: str
    function: Callable
    args: tuple
    kwargs: dict
    max_retries: int = 3
    retry_delay: float = 1.0
    timeout: float = 600.0
    priority: int = 0
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
    
    def __lt__(self, other):
        """Enable priority queue comparison."""
        return self.priority < other.priority

class NativeTaskQueue:
    """Simple native task queue using Python's queue.Queue."""
    
    def __init__(self, max_workers: int = 2):
        self.max_workers = max_workers
        self._queue = queue.PriorityQueue()
        self._workers: List[threading.Thread] = []
        self._shutdown_event = threading.Event()
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._running = False
        self._lock = threading.RLock()
        
    def start(self):
        """Start the task queue workers."""
        with self._lock:
            if self._running:
                logger.warning("Task queue is already running")
                return
                
            self._running = True
            self._shutdown_event.clear()
            
            # Start worker threads
            for i in range(self.max_workers):
                worker = threading.Thread(
                    target=self._worker_loop,
                    name=f"TaskWorker-{i}",
                    daemon=True
                )
                worker.start()
                self._workers.append(worker)
                
            logger.info(f"🚀 Started native task queue with {self.max_workers} workers")
    
    def stop(self):
        """Stop the task queue workers."""
        with self._lock:
            if not self._running:
                return
                
            logger.info("🛑 Stopping native task queue...")
            self._running = False
            self._shutdown_event.set()
            
            # Wait for workers to finish
            for worker in self._workers:
                worker.join(timeout=5.0)
                
            self._workers.clear()
            self._executor.shutdown(wait=True)
            logger.info("✅ Native task queue stopped")
    
    def submit_task(
        self,
        task_type: str,
        session_id: str,
        function: Callable,
        *args,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        timeout: float = 600.0,
        priority: int = 0,
        **kwargs
    ) -> str:
        """Submit a task to the queue."""
        task_id = str(uuid.uuid4())
        
        task = Task(
            task_id=task_id,
            session_id=session_id,
            task_type=task_type,
            function=function,
            args=args,
            kwargs=kwargs,
            max_retries=max_retries,
            retry_delay=retry_delay,
            timeout=timeout,
            priority=priority
        )
        
        # Create task record in storage
        task_record = InMemoryTaskRecord(
            task_id=task_id,
            session_id=session_id,
            task_type=task_type,
            status='pending',
            request_data={'args': args, 'kwargs': kwargs}
        )
        task_storage.create_task_record(task_record)
        
        # Add to priority queue (lower priority number = higher priority)
        self._queue.put((priority, task))
        
        logger.info(f"📤 Submitted task {task_id} of type {task_type}")
        return task_id
    
    def _worker_loop(self):
        """Worker loop that processes tasks from the queue."""
        logger.info(f"🔄 Worker {threading.current_thread().name} started")
        
        while not self._shutdown_event.is_set():
            try:
                # Get task from queue with timeout
                try:
                    priority, task = self._queue.get(timeout=1.0)
                except queue.Empty:
                    continue
                
                # Process the task
                self._process_task(task)
                
            except Exception as e:
                logger.error(f"❌ Worker error: {e}")
                time.sleep(1.0)
        
        logger.info(f"🛑 Worker {threading.current_thread().name} stopped")
    
    def _process_task(self, task: Task):
        """Process a single task with retry logic."""
        logger.info(f"🎯 Processing task {task.task_id} of type {task.task_type}")
        
        # Update task status to started
        task_storage.update_task_status(task.task_id, TaskStatus.STARTED.value)
        
        retry_count = 0
        last_error = None
        
        while retry_count <= task.max_retries:
            try:
                # Execute task with timeout
                future = self._executor.submit(self._execute_task, task)
                result = future.result(timeout=task.timeout)
                
                # Task completed successfully
                task_storage.update_task_status(
                    task.task_id, 
                    TaskStatus.SUCCESS.value, 
                    result_data=result
                )
                
                logger.info(f"✅ Task {task.task_id} completed successfully")
                return
                
            except Exception as e:
                last_error = e
                retry_count += 1
                
                if retry_count <= task.max_retries:
                    logger.warning(f"⚠️ Task {task.task_id} failed (attempt {retry_count}/{task.max_retries + 1}): {e}")
                    time.sleep(task.retry_delay * (2 ** (retry_count - 1)))  # Exponential backoff
                else:
                    logger.error(f"❌ Task {task.task_id} failed after {task.max_retries + 1} attempts: {e}")
        
        # Task failed after all retries
        error_data = {
            'error_message': str(last_error),
            'error_type': type(last_error).__name__,
            'task_id': task.task_id,
            'session_id': task.session_id,
            'retry_count': retry_count
        }
        
        task_storage.update_task_status(
            task.task_id, 
            TaskStatus.FAILURE.value, 
            error_message=str(last_error),
            result_data=error_data
        )
    
    def _execute_task(self, task: Task) -> Dict[str, Any]:
        """Execute a single task."""
        start_time = time.time()
        
        try:
            # Call the task function
            result = task.function(*task.args, **task.kwargs)
            
            # Prepare result data
            result_data = {
                'result': result,
                'execution_time': time.time() - start_time,
                'task_id': task.task_id,
                'session_id': task.session_id,
                'task_type': task.task_type
            }
            
            return result_data
            
        except Exception as e:
            # Add execution context to the error
            error_data = {
                'error_message': str(e),
                'error_type': type(e).__name__,
                'execution_time': time.time() - start_time,
                'task_id': task.task_id,
                'session_id': task.session_id,
                'task_type': task.task_type
            }
            raise Exception(f"Task execution failed: {e}") from e
    
    def get_queue_stats(self) -> Dict[str, int]:
        """Get queue statistics."""
        with self._lock:
            return {
                'pending': self._queue.qsize(),
                'workers': len(self._workers),
                'running': self._running
            }
    
    def clear_queue(self):
        """Clear all pending tasks from the queue."""
        with self._lock:
            cleared_count = 0
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                    cleared_count += 1
                except queue.Empty:
                    break
            
            logger.info(f"🧹 Cleared {cleared_count} pending tasks from queue")
            return cleared_count

# Global task queue instance
_task_queue: Optional[NativeTaskQueue] = None

def get_task_queue() -> NativeTaskQueue:
    """Get the global task queue instance."""
    global _task_queue
    if _task_queue is None:
        _task_queue = NativeTaskQueue(max_workers=2)
    return _task_queue

def start_task_queue():
    """Start the global task queue."""
    queue = get_task_queue()
    queue.start()

def stop_task_queue():
    """Stop the global task queue."""
    global _task_queue
    if _task_queue is not None:
        _task_queue.stop()
        _task_queue = None

def submit_generation_task(generation_params: Dict[str, Any], session_id: str) -> str:
    """Submit an image generation task."""
    from production_pipeline import ProductionDiffusionPipeline
    
    def generate_image_task(task_id: str, session_id: str, params: Dict[str, Any]):
        """Image generation task function."""
        import asyncio
        import time
        from datetime import datetime
        
        start_time = time.time()
        logger.info(f"🎨 Starting image generation task {task_id}")
        
        try:
            # Get pipeline instance
            pipeline = ProductionDiffusionPipeline()
            
            # Ensure model is loaded
            model_name = params.get('model_name')
            if model_name:
                try:
                    pipeline.switch_model(model_name)
                    logger.info(f"✅ Switched to model: {model_name}")
                except Exception as e:
                    logger.warning(f"⚠️ Failed to switch model {model_name}: {e}")
            
            # Load model if not already loaded
            if not pipeline.is_loaded:
                try:
                    logger.info("🔄 Loading model...")
                    asyncio.run(pipeline.load_model())
                    logger.info("✅ Loaded default model")
                except Exception as e:
                    logger.error(f"❌ Failed to load model: {e}")
                    raise
            
            # Extract generation parameters
            prompt = params.get('prompt', '')
            negative_prompt = params.get('negative_prompt', '')
            width = params.get('width', 1024)
            height = params.get('height', 1024)
            num_inference_steps = params.get('num_inference_steps', 20)
            guidance_scale = params.get('guidance_scale', 7.0)
            seed = params.get('seed')
            scheduler = params.get('scheduler', 'DPM++ 2M')
            lora_scale = params.get('lora_scale')
            
            logger.info(f"🎨 Generating image: {prompt[:50]}...")
            
            # Generate image
            generation_start = time.time()
            result = asyncio.run(pipeline.generate_image(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                seed=seed,
                scheduler=scheduler,
                lora_scale=lora_scale
            ))
            generation_time = time.time() - generation_start
            
            # Convert PIL Image to base64
            import base64
            import io
            from PIL import Image
            
            image_data = None
            if result.get('image'):
                buffer = io.BytesIO()
                result['image'].save(buffer, format='PNG')
                image_data = base64.b64encode(buffer.getvalue()).decode()
            
            # Prepare result data
            result_data = {
                'image_data': image_data,
                'inference_time': generation_time,
                'total_time': time.time() - start_time,
                'memory_usage_mb': pipeline.get_memory_usage(),
                'seed_used': result.get('seed_used', seed),
                'model_used': pipeline.current_model_path.stem if pipeline.current_model_path else 'unknown',
                'task_id': task_id,
                'session_id': session_id,
                'parameters': result.get('parameters', {}),
                'actual_dimensions': result.get('actual_dimensions', {})
            }
            
            logger.info(f"✅ Image generation completed for task {task_id} in {result_data['total_time']:.2f}s")
            return result_data
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Image generation failed for task {task_id}: {error_msg}")
            raise
    
    # Create task record
    task_id = str(uuid.uuid4())
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='image_generation',
        status='pending',
        request_data=generation_params
    )
    task_storage.create_task_record(task_record)
    
    # Submit to queue
    queue = get_task_queue()
    return queue.submit_task(
        'image_generation',
        session_id,
        generate_image_task,
        task_id,
        session_id,
        generation_params,
        max_retries=3,
        retry_delay=5.0,
        timeout=600.0
    )

def submit_model_switch_task(model_name: str, session_id: str) -> str:
    """Submit a model switch task."""
    def model_switch_task_func(task_id: str, session_id: str, model_name: str):
        """Model switch task function."""
        import time
        from production_pipeline import ProductionDiffusionPipeline
        
        start_time = time.time()
        logger.info(f"🔄 Starting model switch task {task_id} to {model_name}")
        
        try:
            # Get pipeline instance
            pipeline = ProductionDiffusionPipeline()
            
            # Switch model
            result = pipeline.switch_model(model_name)
            
            # Prepare result data
            result_data = {
                'model_name': model_name,
                'switch_result': result,
                'total_time': time.time() - start_time,
                'memory_usage_mb': pipeline.get_memory_usage(),
                'task_id': task_id,
                'session_id': session_id
            }
            
            logger.info(f"✅ Model switch completed for task {task_id} in {result_data['total_time']:.2f}s")
            return result_data
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Model switch failed for task {task_id}: {error_msg}")
            raise
    
    # Create task record
    task_id = str(uuid.uuid4())
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='model_switch',
        status='pending',
        request_data={'model_name': model_name}
    )
    task_storage.create_task_record(task_record)
    
    # Submit to queue
    queue = get_task_queue()
    return queue.submit_task(
        'model_switch',
        session_id,
        model_switch_task_func,
        task_id,
        session_id,
        model_name,
        max_retries=2,
        retry_delay=3.0,
        timeout=300.0
    )

def submit_model_load_task(model_name: Optional[str], session_id: str) -> str:
    """Submit a model load task."""
    def model_load_task_func(task_id: str, session_id: str, model_name: Optional[str]):
        """Model load task function."""
        import asyncio
        import time
        from production_pipeline import ProductionDiffusionPipeline
        
        start_time = time.time()
        logger.info(f"📥 Starting model load task {task_id} for {model_name or 'default'}")
        
        try:
            # Get pipeline instance
            pipeline = ProductionDiffusionPipeline()
            
            # Load model
            logger.info(f"🔄 Loading model: {model_name or 'default'}")
            result = asyncio.run(pipeline.load_model(model_name))
            
            # Prepare result data
            result_data = {
                'model_name': model_name or 'default',
                'load_result': result,
                'total_time': time.time() - start_time,
                'memory_usage_mb': pipeline.get_memory_usage(),
                'task_id': task_id,
                'session_id': session_id
            }
            
            logger.info(f"✅ Model load completed for task {task_id} in {result_data['total_time']:.2f}s")
            return result_data
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Model load failed for task {task_id}: {error_msg}")
            raise
    
    # Create task record
    task_id = str(uuid.uuid4())
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='model_load',
        status='pending',
        request_data={'model_name': model_name}
    )
    task_storage.create_task_record(task_record)
    
    # Submit to queue
    queue = get_task_queue()
    return queue.submit_task(
        'model_load',
        session_id,
        model_load_task_func,
        task_id,
        session_id,
        model_name,
        max_retries=2,
        retry_delay=3.0,
        timeout=300.0
    )

def submit_cleanup_task(session_id: str) -> str:
    """Submit a cleanup task."""
    def cleanup_task_func(task_id: str, session_id: str):
        """Cleanup task function."""
        import time
        from production_pipeline import ProductionDiffusionPipeline
        
        start_time = time.time()
        logger.info(f"🧹 Starting cleanup task {task_id}")
        
        try:
            # Get pipeline instance
            pipeline = ProductionDiffusionPipeline()
            
            # Perform cleanup
            pipeline.cleanup()
            
            # Prepare result data
            result_data = {
                'cleanup_completed': True,
                'total_time': time.time() - start_time,
                'memory_usage_mb': pipeline.get_memory_usage(),
                'task_id': task_id,
                'session_id': session_id
            }
            
            logger.info(f"✅ Cleanup completed for task {task_id} in {result_data['total_time']:.2f}s")
            return result_data
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Cleanup failed for task {task_id}: {error_msg}")
            raise
    
    # Create task record
    task_id = str(uuid.uuid4())
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='cleanup',
        status='pending',
        request_data={}
    )
    task_storage.create_task_record(task_record)
    
    # Submit to queue
    queue = get_task_queue()
    return queue.submit_task(
        'cleanup',
        session_id,
        cleanup_task_func,
        task_id,
        session_id,
        max_retries=1,
        retry_delay=1.0,
        timeout=60.0
    )

def get_queue_stats() -> Dict[str, Any]:
    """Get queue statistics."""
    queue = get_task_queue()
    native_stats = queue.get_queue_stats()
    memory_stats = task_storage.get_queue_stats()
    
    return {
        'native_queue': native_stats,
        'memory_storage': memory_stats,
        'combined': {
            'pending': native_stats.get('pending', 0),
            'total_success': memory_stats.get('success', 0),
            'total_failure': memory_stats.get('failure', 0),
            'total_tasks': memory_stats.get('total', 0)
        }
    }

def clear_queue():
    """Clear all tasks from the queue."""
    queue = get_task_queue()
    cleared_count = queue.clear_queue()
    from inmemory_task_storage import clear_all_tasks
    memory_cleared = clear_all_tasks()
    
    logger.info(f"🧹 Cleared {cleared_count} queue tasks and {memory_cleared} memory tasks")
    return cleared_count + memory_cleared

# Export functions for compatibility
__all__ = [
    'NativeTaskQueue',
    'get_task_queue',
    'start_task_queue',
    'stop_task_queue',
    'submit_generation_task',
    'submit_model_switch_task',
    'submit_model_load_task',
    'submit_cleanup_task',
    'get_queue_stats',
    'clear_queue'
]
