#!/usr/bin/env python3
"""
Start DreamFast with Native Task Queue
=====================================

Simple startup script for DreamFast using the native task queue system.
This replaces the Huey-based startup scripts.
"""

import asyncio
import logging
import signal
import sys
import time
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi_backend import app
from optimized_native_task_queue import start_optimized_task_queue, stop_optimized_task_queue
import uvicorn

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    """Handle shutdown signals."""
    logger.info(f"🛑 Received signal {signum}, shutting down...")
    stop_optimized_task_queue()
    sys.exit(0)

def main():
    """Main entry point."""
    logger.info("🚀 Starting DreamFast with Native Task Queue")
    
    # Run port cleanup first to avoid conflicts
    logger.info("🧹 Running port cleanup to avoid conflicts...")
    try:
        import subprocess
        cleanup_result = subprocess.run(
            [sys.executable, 'cleanup_ports.py', '--force', '--ports', '8000', '8001'],
            capture_output=True,
            text=True,
            timeout=30
        )
        if cleanup_result.returncode == 0:
            logger.info("✅ Port cleanup completed successfully")
        else:
            logger.warning(f"⚠️  Port cleanup had issues: {cleanup_result.stderr}")
    except subprocess.TimeoutExpired:
        logger.warning("⚠️  Port cleanup timed out, continuing anyway")
    except Exception as e:
        logger.warning(f"⚠️  Port cleanup failed: {e}, continuing anyway")
    
    # Wait for processes to fully terminate
    time.sleep(2)
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start the task queue
        start_optimized_task_queue()
        logger.info("✅ Native task queue started")
        
        # Start the FastAPI server
        logger.info("🌐 Starting FastAPI server on http://0.0.0.0:8000")
        logger.info("📚 API documentation available at http://0.0.0.0:8000/docs")
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=True
        )
        
    except KeyboardInterrupt:
        logger.info("🛑 Shutdown requested by user")
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        sys.exit(1)
    finally:
        # Clean up
        try:
            stop_optimized_task_queue()
            logger.info("✅ Native task queue stopped")
        except Exception as e:
            logger.error(f"❌ Error stopping task queue: {e}")

if __name__ == "__main__":
    main()
