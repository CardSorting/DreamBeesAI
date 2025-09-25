#!/bin/bash
# DreamBeesArt Full-Stack Startup Script
# Simple wrapper for the Python startup script

set -e

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if Python is available
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ Python is not installed or not in PATH"
    exit 1
fi

# Use python3 if available, otherwise use python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

echo "🚀 Starting DreamBeesArt Full-Stack..."
echo "📁 Working directory: $SCRIPT_DIR"
echo "🐍 Using Python: $PYTHON_CMD"

# Run the Python startup script with all arguments passed through
exec "$PYTHON_CMD" scripts/start_fullstack.py "$@"
