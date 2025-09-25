#!/usr/bin/env python3
"""
DreamBeesArt FastAPI Backend Startup Script
========================================

Simple startup script for the DreamBeesArt Diffusion FastAPI backend.
This script provides easy configuration and startup options.
"""

import argparse
import asyncio
import logging
import sys
import time
from pathlib import Path

# Add the backend src directory to Python path
backend_src = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(backend_src))

import uvicorn
from fastapi_backend import app

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main startup function."""
    # Run port cleanup first to avoid conflicts
    logger.info("🧹 Running port cleanup to avoid conflicts...")
    try:
        import subprocess
        cleanup_script = Path(__file__).parent / 'cleanup_ports.py'
        cleanup_result = subprocess.run(
            [sys.executable, str(cleanup_script), '--force', '--ports', '8000', '8001'],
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
    
    parser = argparse.ArgumentParser(
        description="DreamBeesArt Diffusion FastAPI Backend",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start server on default port 8000
  python start_fastapi.py

  # Start server on custom port with auto-reload
  python start_fastapi.py --port 8080 --reload

  # Start server with multiple workers
  python start_fastapi.py --workers 4 --port 8000

  # Start server for development
  python start_fastapi.py --reload --log-level debug
        """
    )
    
    # Server configuration
    parser.add_argument(
        "--host", 
        default="0.0.0.0", 
        help="Host to bind to (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=8000, 
        help="Port to bind to (default: 8000)"
    )
    parser.add_argument(
        "--workers", 
        type=int, 
        default=1, 
        help="Number of worker processes (default: 1)"
    )
    
    # Development options
    parser.add_argument(
        "--reload", 
        action="store_true", 
        help="Enable auto-reload for development"
    )
    parser.add_argument(
        "--log-level", 
        choices=["debug", "info", "warning", "error"], 
        default="info",
        help="Log level (default: info)"
    )
    
    # Performance options
    parser.add_argument(
        "--limit-max-requests", 
        type=int, 
        default=1000,
        help="Maximum requests per worker before restart (default: 1000)"
    )
    parser.add_argument(
        "--timeout-keep-alive", 
        type=int, 
        default=5,
        help="Keep-alive timeout in seconds (default: 5)"
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.workers > 1 and args.reload:
        logger.warning("⚠️  Auto-reload is not compatible with multiple workers. Setting workers to 1.")
        args.workers = 1
    
    # Print startup information
    logger.info("🚀 Starting DreamBeesArt Diffusion FastAPI Backend")
    logger.info(f"📡 Server: http://{args.host}:{args.port}")
    logger.info(f"📚 Documentation: http://{args.host}:{args.port}/docs")
    logger.info(f"📖 ReDoc: http://{args.host}:{args.port}/redoc")
    logger.info(f"⚙️  Workers: {args.workers}")
    logger.info(f"🔄 Auto-reload: {'enabled' if args.reload else 'disabled'}")
    logger.info(f"📊 Log level: {args.log_level}")
    
    # Start the server
    try:
        uvicorn.run(
            "fastapi_backend:app",
            host=args.host,
            port=args.port,
            workers=args.workers,
            reload=args.reload,
            log_level=args.log_level,
            limit_max_requests=args.limit_max_requests,
            timeout_keep_alive=args.timeout_keep_alive,
            access_log=True
        )
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Failed to start server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
