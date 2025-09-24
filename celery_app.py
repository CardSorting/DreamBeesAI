#!/usr/bin/env python3
"""
Celery App for DreamFast
========================

Celery application for handling async image generation tasks.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from celery import Celery
from celery.signals import task_prerun, task_postrun, task_failure

from celery_config import CELERY_CONFIG, TaskStates
from production_pipeline import ProductionDiffusionPipeline
from database import (
    save_generation_record, GenerationRecord, get_session,
    create_task_record, update_task_status, TaskQueueRecord
)

# Set up logging
logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery('dreamfast')
celery_app.config_from_object(CELERY_CONFIG)

# Global pipeline instance for tasks
pipeline_instance: Optional[ProductionDiffusionPipeline] = None

def get_pipeline() -> ProductionDiffusionPipeline:
    """Get or create pipeline instance for Celery tasks."""
    global pipeline_instance
    if pipeline_instance is None:
        pipeline_instance = ProductionDiffusionPipeline()
        logger.info("🚀 Created new pipeline instance for Celery")
    return pipeline_instance

@celery_app.task(bind=True, name='celery_tasks.generate_image_task')
def generate_image_task(self, request_data: Dict[str, Any], session_id: str):
    """
    Celery task for generating images asynchronously.
    
    Args:
        request_data: Image generation parameters
        session_id: User session ID
        
    Returns:
        Dict with generation results
    """
    task_id = self.request.id
    
    try:
        logger.info(f"🎨 Starting image generation task {task_id} for session {session_id}")
        
        # Create task record in database
        task_record = TaskQueueRecord(
            task_id=task_id,
            session_id=session_id,
            task_type='generation',
            status='started',
            request_data=request_data,
            created_at=datetime.utcnow(),
            priority=0
        )
        
        # Save task record to database
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(create_task_record(task_record))
        finally:
            loop.close()
        
        # Update task state to STARTED
        self.update_state(
            state=TaskStates.STARTED,
            meta={'message': 'Initializing generation...', 'progress': 0}
        )
        
        # Get pipeline instance
        pipeline = get_pipeline()
        
        # Update progress
        self.update_state(
            state=TaskStates.STARTED,
            meta={'message': 'Loading model and preparing generation...', 'progress': 10}
        )
        
        # Run the async generation in a new event loop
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
            
            # Update progress
            self.update_state(
                state=TaskStates.STARTED,
                meta={'message': 'Saving generation record...', 'progress': 90}
            )
            
            # Save generation record to database
            generation_record = GenerationRecord(
                session_id=session_id,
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
                image_path=None,  # Will be updated when image is saved
                generation_metadata={
                    'inference_time': result['inference_time'],
                    'total_time': result['total_time'],
                    'memory_usage_mb': result['memory_usage_mb'],
                    'peak_memory_mb': result['peak_memory_mb'],
                    'seed_used': result['seed_used'],
                    'actual_dimensions': result['actual_dimensions'],
                    'parameters': result['parameters']
                },
                created_at=datetime.utcnow()
            )
            
            # Save to database
            record_id = loop.run_until_complete(save_generation_record(generation_record))
            
            # Prepare response
            response_data = {
                'task_id': task_id,
                'success': True,
                'record_id': record_id,
                'metadata': generation_record.generation_metadata,
                'image_ready': True,  # Image is in result['image']
                'message': 'Generation completed successfully'
            }
            
            # Store the image in the result for retrieval
            if 'image' in result:
                # Convert image to base64 for storage in result
                from fastapi_backend import image_to_base64
                response_data['image_data'] = image_to_base64(result['image'])
            
            # Update task status in database to success
            loop2 = asyncio.new_event_loop()
            asyncio.set_event_loop(loop2)
            try:
                loop2.run_until_complete(
                    update_task_status(task_id, 'success', response_data)
                )
            finally:
                loop2.close()
            
            logger.info(f"✅ Image generation task {task_id} completed successfully")
            return response_data
            
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"❌ Image generation task {task_id} failed: {e}")
        
        # Update task status in database to failure
        loop3 = asyncio.new_event_loop()
        asyncio.set_event_loop(loop3)
        try:
            loop3.run_until_complete(
                update_task_status(task_id, 'failure', error_message=str(e))
            )
        finally:
            loop3.close()
        
        self.update_state(
            state=TaskStates.FAILURE,
            meta={'error': str(e), 'message': 'Generation failed'}
        )
        raise

@celery_app.task(name='celery_tasks.process_queue_status')
def process_queue_status():
    """Task to process and update queue status information."""
    try:
        # Get active and pending tasks
        inspect = celery_app.control.inspect()
        
        # Get active tasks
        active_tasks = inspect.active()
        scheduled_tasks = inspect.scheduled()
        reserved_tasks = inspect.reserved()
        
        # Count tasks in each state
        queue_stats = {
            'active': 0,
            'pending': 0,
            'scheduled': 0,
            'reserved': 0,
            'total_queued': 0
        }
        
        if active_tasks:
            queue_stats['active'] = sum(len(tasks) for tasks in active_tasks.values())
        
        if scheduled_tasks:
            queue_stats['scheduled'] = sum(len(tasks) for tasks in scheduled_tasks.values())
            
        if reserved_tasks:
            queue_stats['reserved'] = sum(len(tasks) for tasks in reserved_tasks.values())
            
        queue_stats['pending'] = queue_stats['scheduled'] + queue_stats['reserved']
        queue_stats['total_queued'] = queue_stats['active'] + queue_stats['pending']
        
        logger.info(f"📊 Queue status: {queue_stats}")
        return queue_stats
        
    except Exception as e:
        logger.error(f"❌ Failed to process queue status: {e}")
        return {'error': str(e)}

# Celery signal handlers
@task_prerun.connect
def task_prerun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, **kwds):
    """Handle task prerun signal."""
    logger.info(f"🚀 Task {task_id} starting: {task.name}")

@task_postrun.connect
def task_postrun_handler(sender=None, task_id=None, task=None, args=None, kwargs=None, 
                        retval=None, state=None, **kwds):
    """Handle task postrun signal."""
    logger.info(f"✅ Task {task_id} completed: {task.name} with state {state}")

@task_failure.connect
def task_failure_handler(sender=None, task_id=None, exception=None, traceback=None, einfo=None, **kwds):
    """Handle task failure signal."""
    logger.error(f"❌ Task {task_id} failed: {exception}")

# Utility functions for FastAPI integration
def get_task_status(task_id: str) -> Dict[str, Any]:
    """Get the status of a Celery task."""
    try:
        result = celery_app.AsyncResult(task_id)
        return {
            'task_id': task_id,
            'state': result.state,
            'result': result.result if result.ready() else None,
            'info': result.info
        }
    except Exception as e:
        logger.error(f"Failed to get task status for {task_id}: {e}")
        return {
            'task_id': task_id,
            'state': 'UNKNOWN',
            'result': None,
            'error': str(e)
        }

def get_queue_stats() -> Dict[str, Any]:
    """Get current queue statistics."""
    try:
        # Execute the queue status task synchronously
        result = process_queue_status.apply()
        return result.result
    except Exception as e:
        logger.error(f"Failed to get queue stats: {e}")
        return {'error': str(e)}

def submit_generation_task(request_data: Dict[str, Any], session_id: str) -> str:
    """Submit a new image generation task to the queue."""
    try:
        task = generate_image_task.delay(request_data, session_id)
        logger.info(f"📤 Submitted generation task {task.id} for session {session_id}")
        return task.id
    except Exception as e:
        logger.error(f"Failed to submit generation task: {e}")
        raise

if __name__ == "__main__":
    # Start Celery worker
    celery_app.start()
