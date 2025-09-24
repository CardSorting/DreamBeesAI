#!/usr/bin/env python3
"""
Celery Configuration for DreamFast
=================================

Celery configuration for async image generation processing.
Uses in-memory broker and SQLite result backend for simplicity.
"""

import os
from pathlib import Path
from kombu import Queue

# Database path for SQLite result backend
DATABASE_PATH = Path(__file__).parent / "dreamfast.db"

# Celery Configuration
CELERY_CONFIG = {
    # Broker configuration - using memory broker (simple but not persistent)
    'broker_url': 'memory://',
    'broker_transport_options': {
        'visibility_timeout': 3600,  # 1 hour
        'fanout_prefix': True,
        'fanout_patterns': True
    },
    
    # Result backend configuration - using SQLite
    'result_backend': f'db+sqlite:///{DATABASE_PATH}',
    'result_backend_transport_options': {
        'master_name': 'celery',
    },
    
    # Task routing and queues
    'task_routes': {
        'celery_tasks.generate_image_task': {'queue': 'generation'},
        'celery_tasks.process_queue_status': {'queue': 'status'},
    },
    'task_default_queue': 'generation',
    'task_queues': (
        Queue('generation', routing_key='generation'),
        Queue('status', routing_key='status'),
    ),
    
    # Task execution settings
    'task_serializer': 'json',
    'accept_content': ['json'],
    'result_serializer': 'json',
    'timezone': 'UTC',
    'enable_utc': True,
    
    # Worker settings for sequential processing
    'worker_concurrency': 1,  # Process one task at a time
    'worker_prefetch_multiplier': 1,  # Only prefetch one task
    'task_acks_late': True,  # Acknowledge tasks after completion
    
    # Task execution timeouts
    'task_soft_time_limit': 300,  # 5 minutes soft limit
    'task_time_limit': 600,  # 10 minutes hard limit
    
    # Result backend settings
    'result_expires': 3600,  # Results expire after 1 hour
    
    # Task tracking
    'task_track_started': True,
    'task_send_sent_event': True,
    'worker_send_task_events': True,
    
    # Beat schedule for periodic tasks (if needed)
    'beat_schedule': {},
    
    # Security settings
    'worker_hijack_root_logger': False,
    'worker_log_color': False,
}

# Task states for tracking
class TaskStates:
    PENDING = 'PENDING'
    STARTED = 'STARTED'
    SUCCESS = 'SUCCESS'
    FAILURE = 'FAILURE'
    RETRY = 'RETRY'
    REVOKED = 'REVOKED'
