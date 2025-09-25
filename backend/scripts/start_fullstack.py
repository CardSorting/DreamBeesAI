#!/usr/bin/env python3
"""
DreamBeesArt Full-Stack Startup Script
==================================

This script starts both the FastAPI backend and React frontend with automatic port cleanup.
It ensures clean startup by clearing any processes using the required ports before starting.

Features:
- Automatic port cleanup (default action)
- Concurrent backend and frontend startup
- Process management and cleanup on exit
- Comprehensive error handling
- Status monitoring and reporting
"""

import argparse
import asyncio
import logging
import multiprocessing
import os
import signal
import subprocess
import sys
import time
import threading
from pathlib import Path
from typing import List, Optional, Dict, Any

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProcessManager:
    """Manages backend and frontend processes."""
    
    def __init__(self):
        self.backend_process: Optional[subprocess.Popen] = None
        self.frontend_process: Optional[subprocess.Popen] = None
        self.shutdown_event = threading.Event()
        
    def cleanup_ports(self, ports: List[int], force: bool = True) -> bool:
        """Clean up processes on specified ports."""
        logger.info("🧹 Starting port cleanup...")
        
        try:
            # Import the cleanup functionality
            sys.path.insert(0, str(Path(__file__).parent))
            from cleanup_ports import kill_processes_on_ports
            
            success = kill_processes_on_ports(ports, force=force)
            if success:
                logger.info("✅ Port cleanup completed successfully")
                time.sleep(2)  # Wait for processes to fully terminate
                return True
            else:
                logger.warning("⚠️  Port cleanup had issues")
                return False
                
        except Exception as e:
            logger.error(f"❌ Port cleanup failed: {e}")
            return False
    
    def start_backend(self, host: str = "0.0.0.0", port: int = 8000, 
                     workers: int = 1, reload: bool = False, 
                     log_level: str = "info") -> bool:
        """Start the FastAPI backend."""
        logger.info("🚀 Starting FastAPI backend...")
        
        try:
            # Build the command
            backend_script = Path(__file__).parent / "start_fastapi.py"
            cmd = [
                sys.executable, str(backend_script),
                "--host", host,
                "--port", str(port),
                "--workers", str(workers),
                "--log-level", log_level
            ]
            
            if reload:
                cmd.append("--reload")
            
            # Start the process
            self.backend_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Start a thread to monitor backend output
            backend_thread = threading.Thread(
                target=self._monitor_process_output,
                args=(self.backend_process, "Backend"),
                daemon=True
            )
            backend_thread.start()
            
            # Wait a moment and check if process is still running
            time.sleep(3)
            if self.backend_process.poll() is None:
                logger.info(f"✅ Backend started successfully on http://{host}:{port}")
                return True
            else:
                logger.error("❌ Backend failed to start")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to start backend: {e}")
            return False
    
    def start_frontend(self) -> bool:
        """Start the React frontend."""
        logger.info("🎨 Starting React frontend...")
        
        try:
            # Check if frontend directory exists
            frontend_dir = Path(__file__).parent.parent.parent / "frontend"
            if not frontend_dir.exists():
                logger.error("❌ Frontend directory not found")
                return False
            
            # Check if node_modules exists, install if not
            node_modules = frontend_dir / "node_modules"
            if not node_modules.exists():
                logger.info("📦 Installing frontend dependencies...")
                install_result = subprocess.run(
                    ["npm", "install"],
                    cwd=str(frontend_dir),
                    capture_output=True,
                    text=True
                )
                if install_result.returncode != 0:
                    logger.error(f"❌ Failed to install dependencies: {install_result.stderr}")
                    return False
                logger.info("✅ Dependencies installed successfully")
            
            # Start the frontend development server
            self.frontend_process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=str(frontend_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Start a thread to monitor frontend output
            frontend_thread = threading.Thread(
                target=self._monitor_process_output,
                args=(self.frontend_process, "Frontend"),
                daemon=True
            )
            frontend_thread.start()
            
            # Wait a moment and check if process is still running
            time.sleep(3)
            if self.frontend_process.poll() is None:
                logger.info("✅ Frontend started successfully on http://localhost:3000")
                return True
            else:
                logger.error("❌ Frontend failed to start")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to start frontend: {e}")
            return False
    
    def _monitor_process_output(self, process: subprocess.Popen, name: str):
        """Monitor process output in a separate thread."""
        try:
            for line in iter(process.stdout.readline, ''):
                if line and not self.shutdown_event.is_set():
                    # Log with process name prefix
                    logger.info(f"[{name}] {line.rstrip()}")
        except Exception as e:
            logger.error(f"Error monitoring {name} output: {e}")
    
    def wait_for_services(self):
        """Wait for both services to be ready."""
        logger.info("⏳ Waiting for services to be ready...")
        
        # Wait for backend
        backend_ready = False
        for _ in range(30):  # Wait up to 30 seconds
            if self.backend_process and self.backend_process.poll() is None:
                backend_ready = True
                break
            time.sleep(1)
        
        # Wait for frontend
        frontend_ready = False
        for _ in range(30):  # Wait up to 30 seconds
            if self.frontend_process and self.frontend_process.poll() is None:
                frontend_ready = True
                break
            time.sleep(1)
        
        if backend_ready and frontend_ready:
            logger.info("🎉 Both services are ready!")
            logger.info("📱 Frontend: http://localhost:3000")
            logger.info("📡 Backend API: http://localhost:8000")
            logger.info("📚 API Docs: http://localhost:8000/docs")
            return True
        else:
            logger.error("❌ Services failed to start properly")
            return False
    
    def shutdown(self):
        """Gracefully shutdown all processes."""
        logger.info("🛑 Shutting down services...")
        self.shutdown_event.set()
        
        # Terminate frontend
        if self.frontend_process:
            try:
                self.frontend_process.terminate()
                self.frontend_process.wait(timeout=5)
                logger.info("✅ Frontend terminated")
            except subprocess.TimeoutExpired:
                logger.warning("⚠️  Frontend didn't terminate gracefully, forcing...")
                self.frontend_process.kill()
            except Exception as e:
                logger.error(f"❌ Error terminating frontend: {e}")
        
        # Terminate backend
        if self.backend_process:
            try:
                self.backend_process.terminate()
                self.backend_process.wait(timeout=5)
                logger.info("✅ Backend terminated")
            except subprocess.TimeoutExpired:
                logger.warning("⚠️  Backend didn't terminate gracefully, forcing...")
                self.backend_process.kill()
            except Exception as e:
                logger.error(f"❌ Error terminating backend: {e}")
        
        # Final port cleanup
        logger.info("🧹 Final port cleanup...")
        self.cleanup_ports([8000, 3000], force=True)
        logger.info("✅ Shutdown complete")

def signal_handler(signum, frame, process_manager: ProcessManager):
    """Handle shutdown signals."""
    logger.info(f"\n🛑 Received signal {signum}, shutting down...")
    process_manager.shutdown()
    sys.exit(0)

def main():
    """Main startup function."""
    parser = argparse.ArgumentParser(
        description="DreamBeesArt Full-Stack Startup Script",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start both services with default settings
  python start_fullstack.py

  # Start with custom backend port
  python start_fullstack.py --backend-port 8080

  # Start with backend auto-reload for development
  python start_fullstack.py --reload

  # Skip port cleanup (not recommended)
  python start_fullstack.py --no-cleanup

  # Start with verbose logging
  python start_fullstack.py --log-level debug
        """
    )
    
    # Port cleanup options
    parser.add_argument(
        "--no-cleanup", 
        action="store_true",
        help="Skip port cleanup (not recommended)"
    )
    parser.add_argument(
        "--cleanup-ports",
        nargs="+",
        type=int,
        default=[8000, 3000],
        help="Ports to clean up (default: 8000 3000)"
    )
    
    # Backend configuration
    parser.add_argument(
        "--backend-host",
        default="0.0.0.0",
        help="Backend host (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--backend-port",
        type=int,
        default=8000,
        help="Backend port (default: 8000)"
    )
    parser.add_argument(
        "--backend-workers",
        type=int,
        default=1,
        help="Backend workers (default: 1)"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable backend auto-reload for development"
    )
    
    # Logging
    parser.add_argument(
        "--log-level",
        choices=["debug", "info", "warning", "error"],
        default="info",
        help="Log level (default: info)"
    )
    
    # Development options
    parser.add_argument(
        "--frontend-only",
        action="store_true",
        help="Start only the frontend (assumes backend is already running)"
    )
    parser.add_argument(
        "--backend-only",
        action="store_true",
        help="Start only the backend"
    )
    
    args = parser.parse_args()
    
    # Set logging level
    logging.getLogger().setLevel(getattr(logging, args.log_level.upper()))
    
    # Print startup banner
    print("🚀 DreamBeesArt Full-Stack Startup")
    print("=" * 40)
    
    # Initialize process manager
    process_manager = ProcessManager()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, lambda s, f: signal_handler(s, f, process_manager))
    signal.signal(signal.SIGTERM, lambda s, f: signal_handler(s, f, process_manager))
    
    try:
        # Port cleanup (default action)
        if not args.no_cleanup:
            if not process_manager.cleanup_ports(args.cleanup_ports, force=True):
                logger.warning("⚠️  Port cleanup had issues, but continuing...")
        else:
            logger.warning("⚠️  Skipping port cleanup as requested")
        
        # Start backend (unless frontend-only mode)
        backend_started = True
        if not args.frontend_only:
            backend_started = process_manager.start_backend(
                host=args.backend_host,
                port=args.backend_port,
                workers=args.backend_workers,
                reload=args.reload,
                log_level=args.log_level
            )
        
        # Start frontend (unless backend-only mode)
        frontend_started = True
        if not args.backend_only:
            frontend_started = process_manager.start_frontend()
        
        # Check if both services started successfully
        if not backend_started and not args.frontend_only:
            logger.error("❌ Backend failed to start")
            sys.exit(1)
        
        if not frontend_started and not args.backend_only:
            logger.error("❌ Frontend failed to start")
            sys.exit(1)
        
        # Wait for services to be ready
        if process_manager.wait_for_services():
            logger.info("🎉 DreamBeesArt is ready!")
            logger.info("🛑 Press Ctrl+C to stop all services")
            
            # Keep the main thread alive and monitor processes
            try:
                while True:
                    time.sleep(1)
                    
                    # Check if processes are still running
                    if (process_manager.backend_process and 
                        process_manager.backend_process.poll() is not None):
                        logger.error("❌ Backend process died unexpectedly")
                        break
                    
                    if (process_manager.frontend_process and 
                        process_manager.frontend_process.poll() is not None):
                        logger.error("❌ Frontend process died unexpectedly")
                        break
                        
            except KeyboardInterrupt:
                logger.info("🛑 Shutdown requested by user")
        else:
            logger.error("❌ Services failed to start properly")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        sys.exit(1)
    finally:
        process_manager.shutdown()

if __name__ == "__main__":
    main()
