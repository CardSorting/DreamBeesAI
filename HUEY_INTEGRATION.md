# Huey Task Queue Integration

This document describes the integration of Huey task queue into the DreamFast FastAPI backend for in-memory background task processing.

## Overview

Huey has been integrated to replace the simple task executor with a more robust, feature-rich task queue system. The implementation uses in-memory storage for simplicity while providing advanced features like retries, periodic tasks, and better error handling.

## Architecture

### Components

1. **huey_config.py** - Huey configuration and setup
2. **huey_tasks.py** - Task definitions and submission functions
3. **fastapi_backend.py** - Updated FastAPI endpoints using Huey
4. **start_huey_consumer.py** - Script to start Huey consumer
5. **start_with_huey.py** - Script to start both FastAPI and Huey consumer

### Task Types

- **Image Generation** - Background image generation with progress tracking
- **Model Switching** - Asynchronous model loading and switching
- **Model Loading** - Background model loading operations
- **Resource Cleanup** - Periodic and on-demand resource cleanup
- **Periodic Tasks** - Scheduled maintenance and cleanup tasks

## Configuration

### Huey Settings

```python
# In-memory storage for simplicity
huey = MemoryHuey(
    name='dreamfast-tasks',
    storage=MemoryStorage(),
    immediate=False,  # Asynchronous execution
    max_errors=3,     # Max retries
    retry_delay=1,    # Delay between retries
    retry_backoff=True,  # Exponential backoff
    timeout=600,      # 10 minutes timeout
)
```

### Consumer Settings

```python
CONSUMER_CONFIG = {
    'workers': 2,                    # Number of worker processes
    'periodic': True,                # Enable periodic tasks
    'check_worker_health': True,     # Health monitoring
    'health_check_interval': 30,     # Health check interval
    'scheduler_interval': 1,         # Scheduler interval
}
```

## Usage

### Starting the System

#### Option 1: Start Both Services
```bash
python start_with_huey.py
```

#### Option 2: Start Services Separately
```bash
# Terminal 1: Start FastAPI server
python -m uvicorn fastapi_backend:app --host 0.0.0.0 --port 8000

# Terminal 2: Start Huey consumer
python start_huey_consumer.py
```

#### Option 3: Development Mode
```bash
python start_with_huey.py --reload
```

### API Endpoints

#### Task Management
- `GET /tasks/{task_id}/status` - Get task status
- `GET /tasks/queue/stats` - Get queue statistics
- `POST /tasks/queue/clear` - Clear all tasks

#### Model Operations (Now Asynchronous)
- `POST /models/switch` - Submit model switch task
- `POST /models/load` - Submit model load task
- `POST /cleanup` - Submit cleanup task

#### Image Generation (Still Synchronous for OpenAI Compatibility)
- `POST /v1/images/generations` - Generate images (waits for completion)
- `POST /v1/images/generations/stream` - Stream generation progress

### Task Status States

- **PENDING** - Task submitted, waiting to be processed
- **STARTED** - Task is currently being processed
- **SUCCESS** - Task completed successfully
- **FAILURE** - Task failed with error
- **NOT_FOUND** - Task ID not found

## Features

### Retry Logic
- Automatic retries on failure (up to 3 attempts)
- Exponential backoff between retries
- Configurable retry delays

### Periodic Tasks
- **Periodic Cleanup** - Runs every 6 hours
- **Daily Maintenance** - Runs daily at midnight
- Automatic resource cleanup and statistics collection

### Error Handling
- Comprehensive error logging
- Task failure tracking
- Graceful degradation

### Monitoring
- Queue statistics
- Task status tracking
- Memory usage monitoring
- Health checks

## Testing

Run the integration test:
```bash
python test_huey_integration.py
```

This will test:
- Huey configuration
- Task submission
- Task storage
- Task status checking
- Queue operations

## Migration from Simple Task Executor

The integration maintains backward compatibility with the existing API while adding:

1. **Better Error Handling** - Automatic retries and detailed error tracking
2. **Periodic Tasks** - Scheduled maintenance and cleanup
3. **Queue Management** - Better queue statistics and management
4. **Scalability** - Multiple worker processes
5. **Monitoring** - Enhanced monitoring and health checks

## Configuration Options

### Environment Variables
- `HUEY_WORKERS` - Number of worker processes (default: 2)
- `HUEY_TIMEOUT` - Task timeout in seconds (default: 600)
- `HUEY_MAX_RETRIES` - Maximum retry attempts (default: 3)

### Customization
Modify `huey_config.py` to adjust:
- Task timeouts
- Retry policies
- Worker configuration
- Storage settings

## Troubleshooting

### Common Issues

1. **Tasks Not Processing**
   - Ensure Huey consumer is running
   - Check queue statistics: `GET /tasks/queue/stats`
   - Verify worker processes are active

2. **High Memory Usage**
   - Adjust worker count in `CONSUMER_CONFIG`
   - Enable periodic cleanup tasks
   - Monitor with `GET /tasks/queue/stats`

3. **Task Failures**
   - Check task status: `GET /tasks/{task_id}/status`
   - Review error messages in logs
   - Verify model files and dependencies

### Logs
- FastAPI logs: Standard uvicorn logging
- Huey logs: Consumer process logging
- Task logs: Individual task execution logs

## Performance Considerations

- **Memory Usage** - In-memory storage grows with task history
- **Worker Count** - Adjust based on system resources
- **Task Timeout** - Set appropriate timeouts for different task types
- **Queue Size** - Monitor queue size and clear old tasks periodically

## Future Enhancements

1. **Redis Backend** - Switch to Redis for production scalability
2. **Task Prioritization** - Add priority queues for different task types
3. **Distributed Workers** - Run workers on multiple machines
4. **Task Scheduling** - Advanced scheduling with cron expressions
5. **Metrics Integration** - Prometheus/Grafana monitoring
