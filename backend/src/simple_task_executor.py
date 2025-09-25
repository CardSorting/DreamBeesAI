#!/usr/bin/env python3
"""
Simple Task Executor for DreamBeesArt
=================================

A simple task execution system that bypasses Celery complexity.
"""

import asyncio
import threading
import time
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, Callable
from concurrent.futures import ThreadPoolExecutor
import logging

from inmemory_task_storage import task_storage, InMemoryTaskRecord
from production_pipeline import ProductionDiffusionPipeline

logger = logging.getLogger(__name__)

class SimpleTaskExecutor:
    """Simple task executor that runs tasks in background threads."""
    
    def __init__(self, max_workers: int = 1):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.pipeline = None  # Single shared pipeline instance
        self._running = False
        self._lock = threading.Lock()
    
    def start(self):
        """Start the task executor."""
        with self._lock:
            if not self._running:
                self._running = True
                logger.info(f"🚀 Simple task executor started with {self.max_workers} worker (sequential processing)")
    
    def stop(self):
        """Stop the task executor."""
        with self._lock:
            if self._running:
                self._running = False
                self.executor.shutdown(wait=True)
                if self.pipeline:
                    self.pipeline.cleanup()
                    self.pipeline = None
                logger.info("🛑 Simple task executor stopped")
    
    def submit_generation_task(self, request_data: Dict[str, Any], session_id: str) -> str:
        """Submit a generation task."""
        task_id = str(uuid.uuid4())
        
        # Create task record
        task_record = InMemoryTaskRecord(
            task_id=task_id,
            session_id=session_id,
            task_type='generation',
            status='pending',
            request_data=request_data
        )
        
        # Store task
        task_storage.create_task_record(task_record)
        
        # Submit to executor
        future = self.executor.submit(self._execute_generation_task, task_id, request_data, session_id)
        
        logger.info(f"📤 Submitted generation task {task_id} for session {session_id}")
        return task_id
    
    def _execute_generation_task(self, task_id: str, request_data: Dict[str, Any], session_id: str):
        """Execute a generation task."""
        try:
            logger.info(f"🎨 Starting image generation task {task_id}")
            
            # Update status to started
            task_storage.update_task_status(task_id, 'started')
            
            # Get or create shared pipeline instance
            with self._lock:
                if self.pipeline is None:
                    logger.info("🔧 Creating shared pipeline instance")
                    self.pipeline = ProductionDiffusionPipeline()
                pipeline = self.pipeline
            
            # Run generation in async context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            try:
                result = loop.run_until_complete(
                    pipeline.generate_image(
                        prompt=request_data['prompt'],
                        negative_prompt=request_data.get('negative_prompt'),
                        width=request_data.get('width', 512),
                        height=request_data.get('height', 512),
                        num_inference_steps=request_data.get('num_inference_steps', 20),
                        guidance_scale=request_data.get('guidance_scale', 7.0),
                        seed=request_data.get('seed'),
                        scheduler=request_data.get('scheduler', 'DPM++ 2M'),
                        model_name=request_data.get('model_name'),
                        lora_scale=request_data.get('lora_scale'),
                    )
                )
                
                # Prepare response data
                response_data = {
                    'task_id': task_id,
                    'success': True,
                    'metadata': {
                        'inference_time': result['inference_time'],
                        'total_time': result['total_time'],
                        'memory_usage_mb': result['memory_usage_mb'],
                        'peak_memory_mb': result['peak_memory_mb'],
                        'seed_used': result['seed_used'],
                        'actual_dimensions': result['actual_dimensions'],
                        'parameters': result['parameters']
                    },
                    'image_ready': True,
                    'message': 'Generation completed successfully'
                }
                
                # Store image data if available
                if 'image' in result:
                    from fastapi_backend import image_to_base64
                    response_data['image_data'] = image_to_base64(result['image'])
                
                # Update task status to success
                task_storage.update_task_status(task_id, 'success', response_data)
                
                # Save generation record to database (skip for API-only requests)
                if not request_data.get('api_only', False):
                    try:
                        from fastapi_backend import save_generation_to_session, ImageGenerationRequest
                        
                        # Ensure model field is present for ImageGenerationRequest
                        request_data_for_db = request_data.copy()
                        if 'model_name' in request_data_for_db and 'model' not in request_data_for_db:
                            request_data_for_db['model'] = request_data_for_db['model_name']
                        
                        # Create request object from request_data
                        request = ImageGenerationRequest(**request_data_for_db)
                        
                        # Save to database and get the saved image path
                        saved_image_path = loop.run_until_complete(save_generation_to_session(
                            session_id=session_id,
                            request=request,
                            metadata=response_data['metadata'],
                            image_data=response_data.get('image_data'),
                            api_only=False  # This is a regular UI request, not API-only
                        ))
                        
                        # Add the saved image path to the response data
                        if saved_image_path:
                            response_data['saved_image_url'] = saved_image_path
                        
                        logger.info(f"✅ Saved generation record to database for task {task_id}")
                        
                    except Exception as e:
                        logger.error(f"❌ Failed to save generation record to database: {e}")
                else:
                    logger.info(f"🚫 Skipping database save for API-only request {task_id}")
                
                logger.info(f"✅ Image generation task {task_id} completed successfully")
                
            finally:
                loop.close()
                
        except Exception as e:
            logger.error(f"❌ Image generation task {task_id} failed: {e}")
            task_storage.update_task_status(task_id, 'failure', error_message=str(e))
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get task status."""
        task = task_storage.get_task_record(task_id)
        if not task:
            return {
                'task_id': task_id,
                'state': 'NOT_FOUND',
                'result': None,
                'info': None
            }
        
        # Map internal status to Celery-like status
        status_map = {
            'pending': 'PENDING',
            'started': 'STARTED',
            'success': 'SUCCESS',
            'failure': 'FAILURE'
        }
        
        return {
            'task_id': task_id,
            'state': status_map.get(task.status, 'UNKNOWN'),
            'result': task.result_data if task.status == 'success' else None,
            'info': {
                'message': 'Task in progress' if task.status == 'started' else 'Task completed',
                'progress': 50 if task.status == 'started' else 100 if task.status in ['success', 'failure'] else 0
            }
        }
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics."""
        stats = task_storage.get_queue_stats()
        by_status = stats.get('by_status', {})
        return {
            'active': by_status.get('started', 0),
            'pending': by_status.get('pending', 0),
            'scheduled': 0,
            'reserved': 0,
            'total_queued': by_status.get('pending', 0) + by_status.get('started', 0)
        }

# Global instance
task_executor = SimpleTaskExecutor()

# Convenience functions
def submit_generation_task(request_data: Dict[str, Any], session_id: str) -> str:
    """Submit a generation task."""
    return task_executor.submit_generation_task(request_data, session_id)

def get_task_status(task_id: str) -> Dict[str, Any]:
    """Get task status."""
    return task_executor.get_task_status(task_id)

def get_queue_stats() -> Dict[str, Any]:
    """Get queue statistics."""
    return task_executor.get_queue_stats()

def start_task_executor():
    """Start the task executor."""
    task_executor.start()

def stop_task_executor():
    """Stop the task executor."""
    task_executor.stop()
