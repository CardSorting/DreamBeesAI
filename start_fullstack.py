#!/usr/bin/env python3
"""
DreamFast Full-Stack Startup Script
===================================

This script starts both the FastAPI backend and React frontend simultaneously.
It's designed for development and testing the complete application.
"""

import subprocess
import sys
import os
import time
import signal
import threading
import socket
import psutil
from pathlib import Path

class FullStackManager:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = False
        self.backend_port = 8000
        self.frontend_port = 3000

    def check_prerequisites(self):
        """Check if all prerequisites are met."""
        print("🔍 Checking prerequisites...")
        
        # Check Python
        try:
            result = subprocess.run([sys.executable, '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Python {result.stdout.strip()} detected")
            else:
                print("❌ Python not found")
                return False
        except Exception as e:
            print(f"❌ Python check failed: {e}")
            return False
        
        # Check Node.js
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                version = result.stdout.strip()
                major_version = int(version[1:].split('.')[0])
                if major_version >= 18:
                    print(f"✅ Node.js {version} detected")
                else:
                    print(f"❌ Node.js {version} detected, but version 18+ is required")
                    return False
            else:
                print("❌ Node.js not found")
                return False
        except FileNotFoundError:
            print("❌ Node.js not found. Please install Node.js 18+ from https://nodejs.org/")
            return False
        
        # Check if frontend directory exists
        if not Path('frontend').exists():
            print("❌ Frontend directory not found")
            return False
        
        # Check if backend files exist
        if not Path('fastapi_backend.py').exists():
            print("❌ FastAPI backend not found")
            return False
        
        return True

    def is_port_in_use(self, port):
        """Check if a port is already in use."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('localhost', port))
                return False
            except OSError:
                return True

    def find_processes_on_port(self, port):
        """Find processes using a specific port."""
        processes = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    for conn in proc.connections():
                        if conn.laddr.port == port:
                            processes.append({
                                'pid': proc.info['pid'],
                                'name': proc.info['name'],
                                'cmdline': ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                            })
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        except Exception as e:
            print(f"⚠️  Error scanning processes: {e}")
        return processes

    def kill_existing_processes(self, force=False):
        """Kill existing processes on required ports."""
        print("🔍 Checking for existing processes...")
        
        # Check backend port
        backend_processes = self.find_processes_on_port(self.backend_port)
        if backend_processes:
            print(f"⚠️  Found existing process(es) on port {self.backend_port}:")
            for proc in backend_processes:
                print(f"   - PID {proc['pid']}: {proc['name']} - {proc['cmdline'][:100]}...")
            
            if force:
                for proc in backend_processes:
                    try:
                        psutil.Process(proc['pid']).terminate()
                        print(f"✅ Terminated process {proc['pid']}")
                    except Exception as e:
                        print(f"❌ Failed to terminate process {proc['pid']}: {e}")
            else:
                print(f"❌ Port {self.backend_port} is already in use. Use --no-force to disable automatic termination.")
                return False
        
        # Check frontend port
        frontend_processes = self.find_processes_on_port(self.frontend_port)
        if frontend_processes:
            print(f"⚠️  Found existing process(es) on port {self.frontend_port}:")
            for proc in frontend_processes:
                print(f"   - PID {proc['pid']}: {proc['name']} - {proc['cmdline'][:100]}...")
            
            if force:
                for proc in frontend_processes:
                    try:
                        psutil.Process(proc['pid']).terminate()
                        print(f"✅ Terminated process {proc['pid']}")
                    except Exception as e:
                        print(f"❌ Failed to terminate process {proc['pid']}: {e}")
            else:
                print(f"❌ Port {self.frontend_port} is already in use. Use --no-force to disable automatic termination.")
                return False
        
        if not backend_processes and not frontend_processes:
            print("✅ No existing processes found on required ports")
        
        return True

    def install_frontend_dependencies(self):
        """Install frontend dependencies if needed."""
        if not Path('frontend/node_modules').exists():
            print("📦 Installing frontend dependencies...")
            try:
                result = subprocess.run(['npm', 'install'], cwd='frontend', check=True)
                print("✅ Frontend dependencies installed")
                return True
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install frontend dependencies: {e}")
                return False
        else:
            print("✅ Frontend dependencies already installed")
            return True

    def start_backend(self):
        """Start the FastAPI backend with optimized task queue."""
        print("🚀 Starting FastAPI backend with optimized task queue...")
        try:
            # Use the native startup script that includes the queue
            self.backend_process = subprocess.Popen(
                [sys.executable, 'start_native.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Wait longer for backend to start (queue initialization takes time)
            time.sleep(8)
            if self.backend_process.poll() is None:
                print("✅ FastAPI backend with optimized task queue started on http://localhost:8000")
                return True
            else:
                print("❌ FastAPI backend failed to start")
                # Try to get error output
                try:
                    stdout, stderr = self.backend_process.communicate(timeout=1)
                    if stdout:
                        print(f"Backend stdout: {stdout[-500:]}")  # Last 500 chars
                    if stderr:
                        print(f"Backend stderr: {stderr[-500:]}")  # Last 500 chars
                except:
                    pass
                return False
        except Exception as e:
            print(f"❌ Failed to start backend: {e}")
            return False

    def start_frontend(self):
        """Start the React frontend."""
        print("🎨 Starting React frontend...")
        try:
            # Ensure we're in the right directory and dependencies are installed
            frontend_dir = Path('frontend')
            if not frontend_dir.exists():
                print("❌ Frontend directory not found")
                return False
            
            # Check if node_modules exists, if not install dependencies
            if not (frontend_dir / 'node_modules').exists():
                print("📦 Installing frontend dependencies...")
                install_result = subprocess.run(
                    ['npm', 'install'],
                    cwd='frontend',
                    capture_output=True,
                    text=True
                )
                if install_result.returncode != 0:
                    print(f"❌ Failed to install dependencies: {install_result.stderr}")
                    return False
                print("✅ Frontend dependencies installed")
            
            self.frontend_process = subprocess.Popen(
                ['npm', 'run', 'dev'],
                cwd='frontend',
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Wait longer for frontend to start
            time.sleep(8)
            if self.frontend_process.poll() is None:
                print("✅ React frontend started on http://localhost:3000")
                return True
            else:
                print("❌ React frontend failed to start")
                # Try to get error output
                try:
                    stdout, stderr = self.frontend_process.communicate(timeout=1)
                    if stdout:
                        print(f"Frontend stdout: {stdout[-500:]}")  # Last 500 chars
                    if stderr:
                        print(f"Frontend stderr: {stderr[-500:]}")  # Last 500 chars
                except:
                    pass
                return False
        except Exception as e:
            print(f"❌ Failed to start frontend: {e}")
            return False

    def monitor_processes(self):
        """Monitor both processes and print their output."""
        def monitor_backend():
            if self.backend_process:
                for line in iter(self.backend_process.stdout.readline, ''):
                    if self.running:
                        print(f"[BACKEND] {line.rstrip()}")
                    else:
                        break

        def monitor_frontend():
            if self.frontend_process:
                for line in iter(self.frontend_process.stdout.readline, ''):
                    if self.running:
                        print(f"[FRONTEND] {line.rstrip()}")
                    else:
                        break

        # Start monitoring threads
        backend_thread = threading.Thread(target=monitor_backend, daemon=True)
        frontend_thread = threading.Thread(target=monitor_frontend, daemon=True)
        
        backend_thread.start()
        frontend_thread.start()

    def stop_all(self):
        """Stop both processes."""
        print("\n🛑 Stopping all services...")
        self.running = False
        
        if self.backend_process:
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
                print("✅ Backend stopped")
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
                print("⚠️  Backend force stopped")
        
        if self.frontend_process:
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
                print("✅ Frontend stopped")
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
                print("⚠️  Frontend force stopped")

    def run(self, force=True):
        """Run the full-stack application."""
        print("🎯 DreamFast Full-Stack Startup")
        print("=" * 50)
        
        # Check prerequisites
        if not self.check_prerequisites():
            sys.exit(1)
        
        # Always run port cleanup first to avoid conflicts
        print("🧹 Running port cleanup to avoid conflicts...")
        try:
            cleanup_result = subprocess.run(
                [sys.executable, 'cleanup_ports.py', '--force', '--ports', '8000', '3000', '8001'],
                capture_output=True,
                text=True,
                timeout=30
            )
            if cleanup_result.returncode == 0:
                print("✅ Port cleanup completed successfully")
            else:
                print(f"⚠️  Port cleanup had issues: {cleanup_result.stderr}")
        except subprocess.TimeoutExpired:
            print("⚠️  Port cleanup timed out, continuing anyway")
        except Exception as e:
            print(f"⚠️  Port cleanup failed: {e}, continuing anyway")
        
        # Wait a moment for processes to fully terminate
        time.sleep(3)
        
        # Install frontend dependencies
        if not self.install_frontend_dependencies():
            sys.exit(1)
        
        # Start backend
        if not self.start_backend():
            sys.exit(1)
        
        # Start frontend
        if not self.start_frontend():
            self.stop_all()
            sys.exit(1)
        
        # Set up signal handlers
        def signal_handler(signum, frame):
            self.stop_all()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Start monitoring
        self.running = True
        self.monitor_processes()
        
        print("\n🎉 Full-stack application is running!")
        print("📱 Frontend: http://localhost:3000")
        print("🔗 Backend API: http://localhost:8000")
        print("📚 API Docs: http://localhost:8000/docs")
        print("🛑 Press Ctrl+C to stop all services")
        print("-" * 50)
        
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop_all()

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Start DreamFast full-stack application')
    parser.add_argument('--no-force', action='store_true', 
                       help='Disable automatic termination of existing processes (default: force kill)')
    args = parser.parse_args()
    
    # Force is enabled by default, disable only if --no-force is specified
    force = not args.no_force
    
    manager = FullStackManager()
    manager.run(force=force)

if __name__ == "__main__":
    main()
