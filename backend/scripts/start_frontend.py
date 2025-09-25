#!/usr/bin/env python3
"""
DreamBeesArt Frontend Startup Script
=================================

Simple script to start the React frontend development server.
This script handles the setup and startup of the Vite development server.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_node_version():
    """Check if Node.js is installed and version is compatible."""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            major_version = int(version[1:].split('.')[0])  # Remove 'v' prefix
            if major_version >= 18:
                print(f"✅ Node.js {version} detected")
                return True
            else:
                print(f"❌ Node.js {version} detected, but version 18+ is required")
                return False
        else:
            print("❌ Node.js not found")
            return False
    except FileNotFoundError:
        print("❌ Node.js not found. Please install Node.js 18+ from https://nodejs.org/")
        return False

def check_npm():
    """Check if npm is installed."""
    try:
        result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ npm {result.stdout.strip()} detected")
            return True
        else:
            print("❌ npm not found")
            return False
    except FileNotFoundError:
        print("❌ npm not found")
        return False

def install_dependencies():
    """Install frontend dependencies."""
    print("📦 Installing dependencies...")
    try:
        result = subprocess.run(['npm', 'install'], cwd='frontend', check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def start_dev_server():
    """Start the Vite development server."""
    print("🚀 Starting development server...")
    print("📱 Frontend will be available at: http://localhost:3000")
    print("🔗 API Backend should be running at: http://localhost:8000")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        subprocess.run(['npm', 'run', 'dev'], cwd='frontend', check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start development server: {e}")
        return False
    except KeyboardInterrupt:
        print("\n🛑 Development server stopped")
        return True

def main():
    """Main startup function."""
    print("🎨 DreamBeesArt Frontend Startup")
    print("=" * 40)
    
    # Run port cleanup first to avoid conflicts
    print("🧹 Running port cleanup to avoid conflicts...")
    try:
        import subprocess
        cleanup_result = subprocess.run(
            [sys.executable, 'cleanup_ports.py', '--force', '--ports', '3000'],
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
    
    # Wait for processes to fully terminate
    time.sleep(2)
    
    # Check if we're in the right directory
    if not Path('frontend').exists():
        print("❌ Frontend directory not found. Please run this script from the project root.")
        sys.exit(1)
    
    # Check prerequisites
    if not check_node_version():
        sys.exit(1)
    
    if not check_npm():
        sys.exit(1)
    
    # Check if dependencies are installed
    if not Path('frontend/node_modules').exists():
        print("📦 Dependencies not found, installing...")
        if not install_dependencies():
            sys.exit(1)
    else:
        print("✅ Dependencies already installed")
    
    # Start the development server
    start_dev_server()

if __name__ == "__main__":
    main()
