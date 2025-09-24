#!/usr/bin/env python3
"""
Start Full Stack with Celery Integration
=======================================

Script to start both FastAPI backend and Celery worker for DreamFast.
"""

import asyncio
import subprocess
import sys
import time
import signal
import os
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProcessManager:
    """Manages multiple processes (FastAPI and Celery worker)."""
    
    def __init__(self):
        self.processes = {}
        self.running = False
    
    def start_process(self, name: str, cmd: list, cwd: str = None):
        """Start a process."""
        try:
            logger.info(f"🚀 Starting {name}...")
            process = subprocess.Popen(
                cmd,
                cwd=cwd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            self.processes[name] = process
            logger.info(f"✅ {name} started with PID {process.pid}")
            return process
        except Exception as e:
            logger.error(f"❌ Failed to start {name}: {e}")
            return None
    
    def stop_all(self):
        """Stop all managed processes."""
        logger.info("🛑 Stopping all processes...")
        self.running = False
        
        for name, process in self.processes.items():
            if process and process.poll() is None:
                logger.info(f"🛑 Stopping {name}...")
                try:
                    process.terminate()
                    process.wait(timeout=10)
                    logger.info(f"✅ {name} stopped")
                except subprocess.TimeoutExpired:
                    logger.warning(f"⚠️  {name} didn't stop gracefully, killing...")
                    process.kill()
                    process.wait()
                except Exception as e:
                    logger.error(f"❌ Error stopping {name}: {e}")
    
    def monitor_processes(self):
        """Monitor all processes and restart if needed."""
        while self.running:
            for name, process in list(self.processes.items()):
                if process and process.poll() is not None:
                    logger.warning(f"⚠️  {name} process exited with code {process.returncode}")
                    if self.running:  # Only restart if we're still supposed to be running
                        logger.info(f"🔄 Restarting {name}...")
                        self.restart_process(name)
            
            time.sleep(5)  # Check every 5 seconds
    
    def restart_process(self, name: str):
        """Restart a specific process."""
        if name == "celery_worker":
            self.start_celery_worker()
        elif name == "fastapi":
            self.start_fastapi()
    
    def start_celery_worker(self):
        """Start Celery worker."""
        cmd = [sys.executable, "start_celery_worker.py"]
        return self.start_process("celery_worker", cmd)
    
    def start_fastapi(self):
        """Start FastAPI server."""
        cmd = [
            sys.executable, "-m", "uvicorn",
            "fastapi_backend:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ]
        return self.start_process("fastapi", cmd)
    
    def start_frontend(self):
        """Start frontend development server."""
        frontend_path = Path(__file__).parent / "frontend"
        if frontend_path.exists():
            cmd = ["npm", "run", "dev"]
            return self.start_process("frontend", cmd, cwd=str(frontend_path))
        else:
            logger.warning("⚠️  Frontend directory not found, skipping frontend")
            return None

def signal_handler(signum, frame):
    """Handle shutdown signals."""
    logger.info(f"📡 Received signal {signum}, shutting down...")
    if 'manager' in globals():
        manager.stop_all()
    sys.exit(0)

async def main():
    """Main function to start all services."""
    global manager
    manager = ProcessManager()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("🚀 Starting DreamFast with Celery integration")
    
    # Start Celery worker first (it needs to be ready before FastAPI)
    manager.start_celery_worker()
    
    # Wait a moment for Celery to initialize
    await asyncio.sleep(2)
    
    # Start FastAPI
    manager.start_fastapi()
    
    # Start frontend (optional)
    manager.start_frontend()
    
    manager.running = True
    
    try:
        # Monitor processes
        manager.monitor_processes()
    except KeyboardInterrupt:
        logger.info("📡 Received keyboard interrupt")
    finally:
        manager.stop_all()
        logger.info("✅ All processes stopped")

if __name__ == "__main__":
    asyncio.run(main())
