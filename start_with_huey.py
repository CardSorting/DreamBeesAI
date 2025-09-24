#!/usr/bin/env python3
"""
Start DreamFast with Huey Task Queue
===================================

This script starts both the FastAPI server and Huey consumer.
"""

import os
import sys
import time
import signal
import subprocess
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    """Handle shutdown signals."""
    logger.info(f"🛑 Received signal {signum}, shutting down...")
    sys.exit(0)

def start_fastapi_server(host="0.0.0.0", port=8000, reload=False):
    """Start the FastAPI server."""
    logger.info(f"🚀 Starting FastAPI server on {host}:{port}")
    
    cmd = [
        sys.executable, "-m", "uvicorn",
        "fastapi_backend:app",
        "--host", host,
        "--port", str(port),
        "--log-level", "info"
    ]
    
    if reload:
        cmd.append("--reload")
    
    return subprocess.Popen(cmd)

def start_huey_consumer():
    """Start the Huey consumer."""
    logger.info("🚀 Starting Huey consumer")
    
    cmd = [sys.executable, "start_huey_consumer.py"]
    return subprocess.Popen(cmd)

def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Start DreamFast with Huey task queue")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    parser.add_argument("--consumer-only", action="store_true", help="Start only the Huey consumer")
    parser.add_argument("--server-only", action="store_true", help="Start only the FastAPI server")
    
    args = parser.parse_args()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    processes = []
    
    try:
        if not args.consumer_only:
            # Start FastAPI server
            fastapi_process = start_fastapi_server(args.host, args.port, args.reload)
            processes.append(("FastAPI Server", fastapi_process))
            logger.info("✅ FastAPI server started")
        
        if not args.server_only:
            # Start Huey consumer
            huey_process = start_huey_consumer()
            processes.append(("Huey Consumer", huey_process))
            logger.info("✅ Huey consumer started")
        
        logger.info("🎉 DreamFast is running!")
        logger.info("📖 API Documentation: http://localhost:8000/docs")
        logger.info("🔄 Task Queue: Huey in-memory")
        
        # Wait for processes
        while True:
            time.sleep(1)
            
            # Check if any process has died
            for name, process in processes:
                if process.poll() is not None:
                    logger.error(f"❌ {name} process died with exit code {process.returncode}")
                    # Kill other processes
                    for other_name, other_process in processes:
                        if other_process != process:
                            logger.info(f"🛑 Stopping {other_name}")
                            other_process.terminate()
                            try:
                                other_process.wait(timeout=5)
                            except subprocess.TimeoutExpired:
                                other_process.kill()
                    sys.exit(1)
    
    except KeyboardInterrupt:
        logger.info("🛑 Shutting down...")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
    finally:
        # Clean up processes
        for name, process in processes:
            if process.poll() is None:
                logger.info(f"🛑 Stopping {name}")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    logger.warning(f"⚠️ Force killing {name}")
                    process.kill()
        
        logger.info("✅ Shutdown complete")

if __name__ == "__main__":
    main()
