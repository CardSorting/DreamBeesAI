#!/usr/bin/env python3
"""
Start Celery Worker for DreamFast
=================================

Script to start the Celery worker for processing image generation tasks.
"""

import os
import sys
import logging
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def start_celery_worker():
    """Start the Celery worker."""
    try:
        from celery_app import celery_app
        
        logger.info("🚀 Starting Celery worker for DreamFast")
        logger.info("📋 Worker configuration:")
        logger.info(f"   - Broker: {celery_app.conf.broker_url}")
        logger.info(f"   - Result backend: {celery_app.conf.result_backend}")
        logger.info(f"   - Concurrency: {celery_app.conf.worker_concurrency}")
        logger.info(f"   - Queues: {[q.name for q in celery_app.conf.task_queues]}")
        
        # Start the worker
        celery_app.worker_main([
            'worker',
            '--loglevel=info',
            '--concurrency=1',  # Process one task at a time
            '--queues=generation,status',
            '--hostname=dreamfast-worker@%h'
        ])
        
    except KeyboardInterrupt:
        logger.info("🛑 Celery worker stopped by user")
    except Exception as e:
        logger.error(f"❌ Failed to start Celery worker: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_celery_worker()
