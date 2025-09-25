# DreamBeesArt Backend

This directory contains the FastAPI backend for the DreamBeesArt Diffusion Pipeline.

## Directory Structure

```
backend/
├── src/                    # Core backend source code
│   ├── fastapi_backend.py     # Main FastAPI application
│   ├── production_pipeline.py # Core diffusion pipeline
│   ├── database.py           # Database management
│   ├── session_manager.py    # Session management
│   ├── simple_task_executor.py # Task execution
│   ├── inmemory_task_storage.py # Task storage
│   ├── pipeline_manager.py   # Pipeline management
│   ├── memory_manager.py     # Memory management
│   ├── async_bridge.py       # Async utilities
│   └── optimized_streaming_pipeline.py # Streaming pipeline
├── scripts/                 # Startup and utility scripts
│   ├── start_fastapi.py     # FastAPI startup script
│   ├── start_fullstack.py   # Full-stack startup script
│   ├── start_frontend.py    # Frontend startup script
│   ├── cleanup_ports.py     # Port cleanup utility
│   ├── create_model_registry.py # Model registry creation
│   └── migrate_requirements.py # Requirements migration
├── tests/                   # Backend tests
├── docs/                    # Backend documentation
├── config/                  # Configuration files
│   ├── requirements.txt     # Python dependencies
│   └── requirements-dev.txt # Development dependencies
├── start.sh                 # Shell startup script
├── example_api_usage.py     # API usage examples
├── openai_compatible_examples.py # OpenAI compatibility examples
└── streaming_progress_example.py # Streaming examples
```

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r config/requirements.txt
   ```

2. Start the backend:
   ```bash
   python scripts/start_fastapi.py
   ```

3. Or start the full stack:
   ```bash
   python scripts/start_fullstack.py
   ```

## API Documentation

Once the backend is running, visit:
- API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Configuration

See the `config/` directory for dependency files and configuration options.
