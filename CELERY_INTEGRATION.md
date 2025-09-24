# Celery Integration for DreamFast

This document describes the Celery integration implemented for DreamFast, which enables asynchronous image generation with task queuing and sequential processing.

## Overview

The Celery integration allows users to submit multiple image generation requests without blocking the UI. Tasks are processed sequentially (one at a time) to ensure stable performance and resource management.

## Architecture

### Components

1. **Celery App** (`celery_app.py`)
   - Main Celery application configuration
   - Task definitions for image generation
   - Task status tracking and management

2. **Celery Configuration** (`celery_config.py`)
   - In-memory broker configuration (no Redis required)
   - SQLite result backend
   - Task routing and queue management

3. **Database Integration** (`database.py`)
   - Task queue tracking table
   - Task status persistence
   - Queue statistics

4. **FastAPI Integration** (`fastapi_backend.py`)
   - Async task submission endpoints
   - Task status polling endpoints
   - Queue status endpoints

5. **Frontend Integration** (`frontend/`)
   - Task submission UI
   - Queue status display
   - Real-time task progress tracking

## Features

### ✅ Implemented Features

- **Async Task Submission**: Submit generation tasks without blocking UI
- **Sequential Processing**: Tasks processed one at a time for stability
- **Queue Status Tracking**: Real-time queue statistics and task status
- **Task History**: Track all submitted tasks with status updates
- **Auto-save Results**: Generated images automatically saved to gallery
- **Error Handling**: Comprehensive error handling and user feedback
- **Database Persistence**: All task data persisted in SQLite database

### 🔄 Task Flow

1. **Task Submission**
   - User submits generation request via UI
   - FastAPI creates task and submits to Celery queue
   - Task ID returned to frontend immediately
   - User can continue using the application

2. **Task Processing**
   - Celery worker picks up task from queue
   - Image generation executed sequentially
   - Progress updates stored in database
   - Task status updated throughout lifecycle

3. **Task Completion**
   - Generated image saved to gallery
   - Task marked as completed
   - Frontend polls for completion
   - Result displayed to user

## Configuration

### Celery Configuration

```python
CELERY_CONFIG = {
    'broker_url': 'memory://',  # In-memory broker
    'result_backend': f'db+sqlite:///{DATABASE_PATH}',
    'worker_concurrency': 1,  # Process one task at a time
    'task_acks_late': True,  # Acknowledge after completion
    'task_track_started': True,  # Track task start
}
```

### Database Schema

```sql
CREATE TABLE task_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id TEXT NOT NULL UNIQUE,
    session_id TEXT NOT NULL,
    task_type TEXT NOT NULL,
    status TEXT NOT NULL,
    request_data TEXT,
    result_data TEXT,
    error_message TEXT,
    created_at TEXT NOT NULL,
    started_at TEXT,
    completed_at TEXT,
    priority INTEGER DEFAULT 0
);
```

## API Endpoints

### Task Management

- `POST /generate` - Submit generation task
- `GET /task/{task_id}/status` - Get task status
- `GET /queue/status` - Get queue statistics
- `GET /session/{session_id}/tasks` - Get session tasks

### Request/Response Examples

#### Submit Task
```json
POST /generate
{
  "prompt": "A beautiful landscape",
  "width": 512,
  "height": 512,
  "num_inference_steps": 20
}

Response:
{
  "success": true,
  "task_id": "abc123",
  "queue_position": 3,
  "estimated_wait_time": 90
}
```

#### Get Task Status
```json
GET /task/abc123/status

Response:
{
  "success": true,
  "task_id": "abc123",
  "status": "started",
  "progress": {
    "message": "Processing generation...",
    "progress": 50
  }
}
```

## Usage

### Starting the System

1. **Start Celery Worker**
   ```bash
   python start_celery_worker.py
   ```

2. **Start FastAPI Backend**
   ```bash
   python start_fastapi.py
   ```

3. **Start Frontend** (optional)
   ```bash
   cd frontend && npm run dev
   ```

4. **Start All Services** (recommended)
   ```bash
   python start_fullstack_with_celery.py
   ```

### Frontend Usage

1. **Submit Tasks**
   - Enter prompt and settings
   - Click "Generate" button
   - Task submitted to queue immediately
   - Continue submitting more tasks

2. **Monitor Progress**
   - Queue status shown in real-time
   - Current task progress displayed
   - Task history available

3. **View Results**
   - Completed images auto-saved to gallery
   - Download or view generated images
   - Task metadata preserved

## Monitoring

### Queue Status Page

The Status page now includes:
- Active tasks count
- Pending tasks count
- Completed tasks count
- Failed tasks count
- Real-time queue statistics

### Task Tracking

Each task includes:
- Unique task ID
- Session ID for user isolation
- Request parameters
- Status updates
- Error messages (if any)
- Timestamps for all lifecycle events

## Performance

### Sequential Processing Benefits

- **Stable Memory Usage**: Only one model loaded at a time
- **Consistent Performance**: No resource contention
- **Predictable Timing**: Easier to estimate wait times
- **Error Isolation**: One failed task doesn't affect others

### Optimization Features

- **In-memory Broker**: Fast task queuing without external dependencies
- **SQLite Result Backend**: Persistent task results
- **Efficient Polling**: Frontend polls task status every 2 seconds
- **Auto-cleanup**: Old tasks cleaned up automatically

## Error Handling

### Task Failures

- Tasks marked as failed in database
- Error messages preserved for debugging
- Frontend shows user-friendly error messages
- Failed tasks don't block queue

### System Recovery

- Celery worker can be restarted safely
- Database persists all task information
- Frontend reconnects automatically
- No data loss during restarts

## Testing

### Run Integration Tests

```bash
python test_celery_integration.py
```

This will test:
- Celery app configuration
- Database integration
- Task submission and retrieval
- Queue statistics

### Manual Testing

1. Start the system
2. Submit multiple generation tasks
3. Verify sequential processing
4. Check queue status updates
5. Confirm image generation and saving

## Troubleshooting

### Common Issues

1. **Celery Worker Not Starting**
   - Check Python dependencies
   - Verify database is initialized
   - Check for port conflicts

2. **Tasks Not Processing**
   - Verify Celery worker is running
   - Check database connectivity
   - Review Celery logs

3. **Frontend Not Updating**
   - Check API connectivity
   - Verify polling is working
   - Check browser console for errors

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

### Planned Features

- **Priority Queues**: VIP users get priority processing
- **Batch Processing**: Submit multiple tasks at once
- **Task Scheduling**: Schedule tasks for later execution
- **Webhook Notifications**: Notify external systems of completion
- **Task Templates**: Save and reuse common generation settings

### Scalability Options

- **Multiple Workers**: Scale to multiple Celery workers
- **Redis Broker**: Upgrade to Redis for better performance
- **Distributed Processing**: Spread workers across machines
- **Load Balancing**: Distribute tasks across multiple servers

## Conclusion

The Celery integration provides a robust foundation for asynchronous image generation while maintaining simplicity and reliability. The sequential processing model ensures stable performance while the comprehensive tracking system provides full visibility into task execution.

The system is designed to be easily extensible and can be scaled up as needed while maintaining the current user experience.
