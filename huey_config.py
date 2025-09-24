#!/usr/bin/env python3
"""
Huey Configuration for DreamFast
===============================

In-memory task queue configuration using Huey for background task processing.
"""

import os
import logging
from huey import MemoryHuey
from huey.consumer import Consumer
from huey.storage import MemoryStorage

# Set up logging
logger = logging.getLogger(__name__)

# Configure Huey with in-memory storage
huey = MemoryHuey(
    name='dreamfast-tasks',
    storage=MemoryStorage(),
    immediate=False,  # Set to True for synchronous execution (useful for testing)
    utc=True,
    blocking=False,  # Non-blocking task submission
    max_errors=3,    # Max retries before giving up
    retry_delay=1,   # Delay between retries in seconds
    retry_backoff=True,  # Exponential backoff
    retry_backoff_max=60,  # Max backoff delay
    store_none=False,  # Don't store None results
    store_errors=True,  # Store error information
    always_eager=False,  # Don't execute tasks immediately
    eager=False,  # Use actual task queue
    result_store=True,  # Store task results
    result_store_ttl=3600,  # Results expire after 1 hour
    result_store_max_size=1000,  # Max number of results to store
    events=True,  # Enable task events
    store_errors_ttl=3600,  # Error information expires after 1 hour
    store_errors_max_size=1000,  # Max number of errors to store
)

# Task configuration
TASK_CONFIG = {
    'max_retries': 3,
    'retry_delay': 1,
    'retry_backoff': True,
    'retry_backoff_max': 60,
    'timeout': 600,  # 10 minutes timeout for image generation
    'include_task': True,  # Include task metadata in results
}

# Consumer configuration
CONSUMER_CONFIG = {
    'workers': 2,  # Number of worker processes
    'periodic': True,  # Enable periodic tasks
    'check_worker_health': True,  # Check worker health
    'health_check_interval': 30,  # Health check interval in seconds
    'scheduler_interval': 1,  # Scheduler interval in seconds
    'max_errors': 1000,  # Max errors before stopping
    'backoff': 1.15,  # Backoff multiplier
    'max_backoff': 60,  # Max backoff delay
    'utc': True,
    'logfile': None,  # Log to stdout
    'loglevel': 'INFO',
    'simple_log': False,
    'flush_locks': False,
    'extra_locks': None,
    'initial_delay': 0.1,
    'backoff_jitter': 0.15,
}

def get_huey():
    """Get the configured Huey instance."""
    return huey

def get_consumer():
    """Get a configured consumer instance."""
    return Consumer(huey, **CONSUMER_CONFIG)

def start_consumer():
    """Start the Huey consumer in a separate process."""
    try:
        consumer = get_consumer()
        logger.info("🚀 Starting Huey consumer...")
        consumer.run()
    except KeyboardInterrupt:
        logger.info("🛑 Huey consumer stopped by user")
    except Exception as e:
        logger.error(f"❌ Huey consumer error: {e}")
        raise

def stop_consumer():
    """Stop the Huey consumer."""
    try:
        # Huey doesn't have a built-in stop method, but we can clear the queue
        huey.clear()
        logger.info("🛑 Huey consumer stopped")
    except Exception as e:
        logger.error(f"❌ Error stopping Huey consumer: {e}")

def get_queue_stats():
    """Get queue statistics."""
    try:
        # Get pending tasks count
        pending_tasks = huey.pending()
        pending_count = len(pending_tasks) if hasattr(pending_tasks, '__len__') else 0
        
        # Get scheduled tasks count
        scheduled_tasks = huey.scheduled()
        scheduled_count = len(scheduled_tasks) if hasattr(scheduled_tasks, '__len__') else 0
        
        # Get results count (approximate)
        results = huey.results
        results_count = len(results) if hasattr(results, '__len__') else 0
        
        return {
            'pending': pending_count,
            'scheduled': scheduled_count,
            'results': results_count,
            'total': pending_count + scheduled_count + results_count
        }
    except Exception as e:
        logger.error(f"❌ Error getting queue stats: {e}")
        return {
            'pending': 0,
            'scheduled': 0,
            'results': 0,
            'total': 0
        }

def clear_queue():
    """Clear all tasks from the queue."""
    try:
        # Clear pending tasks
        pending_tasks = huey.pending()
        if hasattr(pending_tasks, '__iter__'):
            for task in pending_tasks:
                try:
                    huey.revoke(task.id)
                except:
                    pass
        
        # Clear scheduled tasks
        scheduled_tasks = huey.scheduled()
        if hasattr(scheduled_tasks, '__iter__'):
            for task in scheduled_tasks:
                try:
                    huey.revoke(task.id)
                except:
                    pass
        
        logger.info("🧹 Cleared Huey task queue")
    except Exception as e:
        logger.error(f"❌ Error clearing queue: {e}")

# Task decorators with common configuration
def task(**kwargs):
    """Create a task decorator with default configuration."""
    config = TASK_CONFIG.copy()
    config.update(kwargs)
    return huey.task(**config)

def periodic_task(cron=None, **kwargs):
    """Create a periodic task decorator with default configuration."""
    config = TASK_CONFIG.copy()
    config.update(kwargs)
    if cron:
        return huey.periodic_task(cron, **config)
    else:
        return huey.periodic_task(**config)

# Export commonly used functions
__all__ = [
    'huey',
    'get_huey',
    'get_consumer',
    'start_consumer',
    'stop_consumer',
    'get_queue_stats',
    'clear_queue',
    'task',
    'periodic_task',
    'TASK_CONFIG',
    'CONSUMER_CONFIG'
]
