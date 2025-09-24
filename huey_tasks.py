#!/usr/bin/env python3
"""
Huey Tasks for DreamFast
========================

Background task definitions using Huey for image generation and other operations.
"""

import asyncio
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

from huey_config import task, periodic_task, get_huey
from production_pipeline import ProductionDiffusionPipeline
from inmemory_task_storage import task_storage, InMemoryTaskRecord

# Set up logging
logger = logging.getLogger(__name__)

# Global pipeline instance for tasks
_pipeline_instance: Optional[ProductionDiffusionPipeline] = None

def run_async_in_sync(coro):
    """Helper function to run async coroutines in sync context for Huey tasks."""
    import asyncio
    try:
        # Try to get existing event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is running, we need to create a new one
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(coro)
            finally:
                loop.close()
        else:
            # Use existing loop
            return loop.run_until_complete(coro)
    except RuntimeError:
        # No event loop exists, create a new one
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(coro)
        finally:
            loop.close()

def get_pipeline_instance() -> ProductionDiffusionPipeline:
    """Get or create pipeline instance for tasks."""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = ProductionDiffusionPipeline()
        logger.info("🚀 Created new pipeline instance for Huey tasks")
    return _pipeline_instance

@task(timeout=600, retries=3, retry_delay=5)
def generate_image_task(
    task_id: str,
    session_id: str,
    generation_params: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Background task for image generation.
    
    Args:
        task_id: Unique task identifier
        session_id: Session identifier
        generation_params: Generation parameters
        
    Returns:
        Dict containing generation results
    """
    start_time = time.time()
    logger.info(f"🎨 Starting image generation task {task_id}")
    logger.info(f"📋 Task parameters: {generation_params}")
    
    try:
        # Update task status to started
        task_storage.update_task_status(task_id, 'started')
        logger.info(f"✅ Task {task_id} status updated to 'started'")
        
        # Get pipeline instance
        pipeline = get_pipeline_instance()
        
        # Ensure model is loaded
        model_name = generation_params.get('model_name')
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
                run_async_in_sync(pipeline.load_model())
                logger.info("✅ Loaded default model")
            except Exception as e:
                logger.error(f"❌ Failed to load model: {e}")
                raise
        
        # Extract generation parameters
        prompt = generation_params.get('prompt', '')
        negative_prompt = generation_params.get('negative_prompt', '')
        width = generation_params.get('width', 1024)
        height = generation_params.get('height', 1024)
        num_inference_steps = generation_params.get('num_inference_steps', 20)
        guidance_scale = generation_params.get('guidance_scale', 7.0)
        seed = generation_params.get('seed')
        scheduler = generation_params.get('scheduler', 'DPM++ 2M')
        lora_scale = generation_params.get('lora_scale')
        
        logger.info(f"🎨 Generating image: {prompt[:50]}...")
        
        # Generate image
        generation_start = time.time()
        logger.info("🚀 Starting image generation...")
        result = run_async_in_sync(pipeline.generate_image(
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
        
        # Prepare result data
        result_data = {
            'image': result.get('image'),  # PIL Image object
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
        
        # Update task status to success
        task_storage.update_task_status(task_id, 'success', result_data=result_data)
        
        logger.info(f"✅ Image generation completed for task {task_id} in {result_data['total_time']:.2f}s")
        
        return result_data
        
    except Exception as e:
        error_msg = str(e)
        import traceback
        error_traceback = traceback.format_exc()
        
        logger.error(f"❌ Image generation failed for task {task_id}: {error_msg}")
        logger.error(f"❌ Full traceback: {error_traceback}")
        
        # Update task status to failure with detailed error info
        error_data = {
            'error_message': error_msg,
            'error_type': type(e).__name__,
            'error_traceback': error_traceback,
            'task_id': task_id,
            'session_id': session_id,
            'generation_params': generation_params
        }
        task_storage.update_task_status(task_id, 'failure', error_message=error_msg, result_data=error_data)
        
        # Re-raise the exception so Huey can handle retries
        raise

@task(timeout=300, retries=2, retry_delay=3)
def model_switch_task(
    task_id: str,
    session_id: str,
    model_name: str
) -> Dict[str, Any]:
    """
    Background task for model switching.
    
    Args:
        task_id: Unique task identifier
        session_id: Session identifier
        model_name: Name of the model to switch to
        
    Returns:
        Dict containing switch results
    """
    start_time = time.time()
    logger.info(f"🔄 Starting model switch task {task_id} to {model_name}")
    
    try:
        # Update task status to started
        task_storage.update_task_status(task_id, 'started')
        
        # Get pipeline instance
        pipeline = get_pipeline_instance()
        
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
        
        # Update task status to success
        task_storage.update_task_status(task_id, 'success', result_data=result_data)
        
        logger.info(f"✅ Model switch completed for task {task_id} in {result_data['total_time']:.2f}s")
        
        return result_data
        
    except Exception as e:
        error_msg = str(e)
        import traceback
        error_traceback = traceback.format_exc()
        
        logger.error(f"❌ Model switch failed for task {task_id}: {error_msg}")
        logger.error(f"❌ Full traceback: {error_traceback}")
        
        # Update task status to failure with detailed error info
        error_data = {
            'error_message': error_msg,
            'error_type': type(e).__name__,
            'error_traceback': error_traceback,
            'task_id': task_id,
            'session_id': session_id,
            'model_name': model_name
        }
        task_storage.update_task_status(task_id, 'failure', error_message=error_msg, result_data=error_data)
        
        # Re-raise the exception so Huey can handle retries
        raise

@task(timeout=300, retries=2, retry_delay=3)
def model_load_task(
    task_id: str,
    session_id: str,
    model_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Background task for model loading.
    
    Args:
        task_id: Unique task identifier
        session_id: Session identifier
        model_name: Optional name of the model to load
        
    Returns:
        Dict containing load results
    """
    start_time = time.time()
    logger.info(f"📥 Starting model load task {task_id} for {model_name or 'default'}")
    
    try:
        # Update task status to started
        task_storage.update_task_status(task_id, 'started')
        
        # Get pipeline instance
        pipeline = get_pipeline_instance()
        
        # Load model
        logger.info(f"🔄 Loading model: {model_name or 'default'}")
        result = run_async_in_sync(pipeline.load_model(model_name))
        
        # Prepare result data
        result_data = {
            'model_name': model_name or 'default',
            'load_result': result,
            'total_time': time.time() - start_time,
            'memory_usage_mb': pipeline.get_memory_usage(),
            'task_id': task_id,
            'session_id': session_id
        }
        
        # Update task status to success
        task_storage.update_task_status(task_id, 'success', result_data=result_data)
        
        logger.info(f"✅ Model load completed for task {task_id} in {result_data['total_time']:.2f}s")
        
        return result_data
        
    except Exception as e:
        error_msg = str(e)
        import traceback
        error_traceback = traceback.format_exc()
        
        logger.error(f"❌ Model load failed for task {task_id}: {error_msg}")
        logger.error(f"❌ Full traceback: {error_traceback}")
        
        # Update task status to failure with detailed error info
        error_data = {
            'error_message': error_msg,
            'error_type': type(e).__name__,
            'error_traceback': error_traceback,
            'task_id': task_id,
            'session_id': session_id,
            'model_name': model_name
        }
        task_storage.update_task_status(task_id, 'failure', error_message=error_msg, result_data=error_data)
        
        # Re-raise the exception so Huey can handle retries
        raise

@task(timeout=60, retries=1, retry_delay=1)
def cleanup_task(
    task_id: str,
    session_id: str
) -> Dict[str, Any]:
    """
    Background task for resource cleanup.
    
    Args:
        task_id: Unique task identifier
        session_id: Session identifier
        
    Returns:
        Dict containing cleanup results
    """
    start_time = time.time()
    logger.info(f"🧹 Starting cleanup task {task_id}")
    
    try:
        # Update task status to started
        task_storage.update_task_status(task_id, 'started')
        
        # Get pipeline instance
        pipeline = get_pipeline_instance()
        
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
        
        # Update task status to success
        task_storage.update_task_status(task_id, 'success', result_data=result_data)
        
        logger.info(f"✅ Cleanup completed for task {task_id} in {result_data['total_time']:.2f}s")
        
        return result_data
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"❌ Cleanup failed for task {task_id}: {error_msg}")
        
        # Update task status to failure
        task_storage.update_task_status(task_id, 'failure', error_message=error_msg)
        
        # Re-raise the exception so Huey can handle retries
        raise

@periodic_task(cron='0 */6 * * *')  # Every 6 hours
def periodic_cleanup_task():
    """
    Periodic cleanup task that runs every 6 hours.
    """
    logger.info("🧹 Starting periodic cleanup task")
    
    try:
        # Get pipeline instance
        pipeline = get_pipeline_instance()
        
        # Perform cleanup
        pipeline.cleanup()
        
        # Get queue stats
        huey = get_huey()
        queue_stats = {
            'pending': len(huey.pending()),
            'scheduled': len(huey.scheduled()),
            'results': len(huey.results)
        }
        
        logger.info(f"✅ Periodic cleanup completed. Queue stats: {queue_stats}")
        
        return {
            'cleanup_completed': True,
            'queue_stats': queue_stats,
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Periodic cleanup failed: {e}")
        raise

@periodic_task(cron='0 0 * * *')  # Daily at midnight
def daily_maintenance_task():
    """
    Daily maintenance task.
    """
    logger.info("🔧 Starting daily maintenance task")
    
    try:
        # Get pipeline instance
        pipeline = get_pipeline_instance()
        
        # Get system stats
        memory_usage = pipeline.get_memory_usage()
        current_model = pipeline.current_model_path.stem if pipeline.current_model_path else None
        available_models = len(pipeline.get_available_models())
        
        # Get queue stats
        huey = get_huey()
        queue_stats = {
            'pending': len(huey.pending()),
            'scheduled': len(huey.scheduled()),
            'results': len(huey.results)
        }
        
        # Get task storage stats
        storage_stats = task_storage.get_queue_stats()
        
        logger.info(f"📊 Daily maintenance completed. Memory: {memory_usage:.2f}MB, "
                   f"Model: {current_model}, Queue: {queue_stats}, Storage: {storage_stats}")
        
        return {
            'maintenance_completed': True,
            'memory_usage_mb': memory_usage,
            'current_model': current_model,
            'available_models': available_models,
            'queue_stats': queue_stats,
            'storage_stats': storage_stats,
            'timestamp': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Daily maintenance failed: {e}")
        raise

# Task submission functions
def submit_generation_task(generation_params: Dict[str, Any], session_id: str) -> str:
    """
    Submit an image generation task to Huey.
    
    Args:
        generation_params: Generation parameters
        session_id: Session identifier
        
    Returns:
        Task ID
    """
    import uuid
    
    task_id = str(uuid.uuid4())
    
    # Create task record
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='image_generation',
        status='pending',
        request_data=generation_params
    )
    
    # Store task record
    task_storage.create_task_record(task_record)
    
    # Submit to Huey
    huey_task = generate_image_task(task_id, session_id, generation_params)
    # Actually queue the task by calling it (this queues it, doesn't execute immediately)
    huey_task()
    
    logger.info(f"📤 Submitted generation task {task_id} to Huey")
    
    return task_id

def submit_model_switch_task(model_name: str, session_id: str) -> str:
    """
    Submit a model switch task to Huey.
    
    Args:
        model_name: Name of the model to switch to
        session_id: Session identifier
        
    Returns:
        Task ID
    """
    import uuid
    
    task_id = str(uuid.uuid4())
    
    # Create task record
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='model_switch',
        status='pending',
        request_data={'model_name': model_name}
    )
    
    # Store task record
    task_storage.create_task_record(task_record)
    
    # Submit to Huey
    huey_task = model_switch_task(task_id, session_id, model_name)
    # Actually queue the task by calling it (this queues it, doesn't execute immediately)
    huey_task()
    
    logger.info(f"📤 Submitted model switch task {task_id} to Huey")
    
    return task_id

def submit_model_load_task(model_name: Optional[str], session_id: str) -> str:
    """
    Submit a model load task to Huey.
    
    Args:
        model_name: Optional name of the model to load
        session_id: Session identifier
        
    Returns:
        Task ID
    """
    import uuid
    
    task_id = str(uuid.uuid4())
    
    # Create task record
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='model_load',
        status='pending',
        request_data={'model_name': model_name}
    )
    
    # Store task record
    task_storage.create_task_record(task_record)
    
    # Submit to Huey
    huey_task = model_load_task(task_id, session_id, model_name)
    # Actually queue the task by calling it (this queues it, doesn't execute immediately)
    huey_task()
    
    logger.info(f"📤 Submitted model load task {task_id} to Huey")
    
    return task_id

def submit_cleanup_task(session_id: str) -> str:
    """
    Submit a cleanup task to Huey.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Task ID
    """
    import uuid
    
    task_id = str(uuid.uuid4())
    
    # Create task record
    task_record = InMemoryTaskRecord(
        task_id=task_id,
        session_id=session_id,
        task_type='cleanup',
        status='pending',
        request_data={}
    )
    
    # Store task record
    task_storage.create_task_record(task_record)
    
    # Submit to Huey
    huey_task = cleanup_task(task_id, session_id)
    # Actually queue the task by calling it (this queues it, doesn't execute immediately)
    huey_task()
    
    logger.info(f"📤 Submitted cleanup task {task_id} to Huey")
    
    return task_id

# Export functions
__all__ = [
    'generate_image_task',
    'model_switch_task',
    'model_load_task',
    'cleanup_task',
    'periodic_cleanup_task',
    'daily_maintenance_task',
    'submit_generation_task',
    'submit_model_switch_task',
    'submit_model_load_task',
    'submit_cleanup_task'
]
