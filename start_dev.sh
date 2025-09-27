#!/bin/bash
# DreamBeesArt Development Startup Script
# Starts backend and frontend for Tauri development

set -e

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting DreamBeesArt Development Environment..."

# Start backend in background
echo "📡 Starting backend API server..."
cd backend
nohup python3 scripts/start_fastapi.py > backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to be ready
echo "⏳ Waiting for backend to initialize..."
sleep 15

# Check if backend is responding
echo "🔍 Checking backend health..."
for i in {1..20}; do
    if curl -s http://localhost:8000/status > /dev/null 2>&1; then
        echo "✅ Backend is ready!"
        break
    fi
    if [ $i -eq 20 ]; then
        echo "❌ Backend failed to start after 20 attempts"
        echo "📋 Backend logs:"
        tail -20 backend/backend.log
        kill $BACKEND_PID 2>/dev/null || true
        exit 1
    fi
    echo "⏳ Waiting for backend... (attempt $i/20)"
    sleep 3
done

# Start frontend
echo "🎨 Starting frontend development server..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "✅ Development environment started!"
echo "📡 Backend: http://localhost:8000"
echo "🎨 Frontend: http://localhost:5173"
echo "🛑 Press Ctrl+C to stop all services"

# Function to cleanup on exit
cleanup() {
    echo "🛑 Shutting down services..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
