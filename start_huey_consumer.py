#!/usr/bin/env python3
"""
Huey Consumer Startup Script for DreamFast
==========================================

This script starts the Huey consumer process to handle background tasks.
Run this in a separate terminal or as a background service.
"""

import sys
import logging
import signal
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from huey_config import start_consumer, stop_consumer

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(signum, frame):
    """Handle shutdown signals."""
    logger.info(f"🛑 Received signal {signum}, shutting down...")
    stop_consumer()
    sys.exit(0)

def main():
    """Main entry point."""
    logger.info("🚀 Starting DreamFast Huey Consumer")
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start the consumer
        start_consumer()
    except KeyboardInterrupt:
        logger.info("🛑 Consumer stopped by user")
    except Exception as e:
        logger.error(f"❌ Consumer error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
