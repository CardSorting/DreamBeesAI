# DreamBeesArt Full-Stack Startup

## Quick Start

The easiest way to start both the backend and frontend is using the unified startup script:

```bash
python start_fullstack.py
```

This will:
1. **Automatically clear all ports** (8000 for backend, 3000 for frontend) - this is the default action
2. Start the FastAPI backend on `http://localhost:8000`
3. Start the React frontend on `http://localhost:3000`
4. Monitor both processes and handle graceful shutdown

## Features

- **Automatic Port Cleanup**: Clears ports 8000 and 3000 before starting (default behavior)
- **Concurrent Startup**: Starts both backend and frontend simultaneously
- **Process Management**: Monitors both processes and handles cleanup on exit
- **Signal Handling**: Gracefully shuts down on Ctrl+C or SIGTERM
- **Error Handling**: Comprehensive error reporting and recovery
- **Development Mode**: Supports backend auto-reload for development

## Usage Options

### Basic Usage
```bash
# Start both services with default settings
python start_fullstack.py
```

### Custom Backend Port
```bash
# Start backend on custom port
python start_fullstack.py --backend-port 8080
```

### Development Mode
```bash
# Enable backend auto-reload for development
python start_fullstack.py --reload
```

### Frontend Only
```bash
# Start only frontend (assumes backend is already running)
python start_fullstack.py --frontend-only
```

### Backend Only
```bash
# Start only backend
python start_fullstack.py --backend-only
```

### Skip Port Cleanup (Not Recommended)
```bash
# Skip automatic port cleanup
python start_fullstack.py --no-cleanup
```

### Custom Port Cleanup
```bash
# Clean up specific ports
python start_fullstack.py --cleanup-ports 8000 3000 8080
```

### Verbose Logging
```bash
# Enable debug logging
python start_fullstack.py --log-level debug
```

## Port Configuration

By default, the script uses:
- **Backend**: `http://localhost:8000`
- **Frontend**: `http://localhost:3000`

The frontend is configured to proxy API requests to the backend automatically.

## Access Points

Once started, you can access:
- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

## Shutdown

To stop all services:
- Press `Ctrl+C` in the terminal
- The script will gracefully terminate both processes
- Ports will be cleaned up automatically

## Troubleshooting

### Port Already in Use
The script automatically handles this by clearing ports before starting. If you encounter issues:
1. Make sure no other applications are using ports 8000 or 3000
2. Try running with `--no-cleanup` to skip automatic cleanup
3. Manually run `python cleanup_ports.py --force` to clear ports

### Services Won't Start
1. Check that all dependencies are installed:
   - Backend: `pip install -r requirements.txt`
   - Frontend: `npm install` (in the frontend directory)
2. Verify Node.js 18+ is installed for the frontend
3. Check the logs for specific error messages

### Frontend Dependencies Missing
The script automatically installs frontend dependencies if they're missing, but you can also install them manually:
```bash
cd frontend
npm install
```

## Development Workflow

For development, use:
```bash
python start_fullstack.py --reload
```

This enables:
- Backend auto-reload when Python files change
- Frontend hot reload (built into Vite)
- Real-time development feedback

## Production Considerations

For production deployment, consider:
- Using `--backend-workers` to set multiple worker processes
- Disabling `--reload` for better performance
- Using a reverse proxy like nginx
- Setting up proper process management with systemd or similar
