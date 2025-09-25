#!/usr/bin/env python3
"""
Port Cleanup Script for DreamBeesArt
=================================

This script helps clean up any processes that might be using the ports
needed by DreamBeesArt (8000 for backend, 3000 for frontend).
"""

import subprocess
import sys
import psutil
import signal
import time

def find_processes_on_port(port):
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

def kill_processes_on_ports(ports, force=False):
    """Kill processes on specified ports."""
    for port in ports:
        processes = find_processes_on_port(port)
        if processes:
            print(f"🔍 Found {len(processes)} process(es) on port {port}:")
            for proc in processes:
                print(f"   - PID {proc['pid']}: {proc['name']} - {proc['cmdline'][:100]}...")
            
            if force:
                for proc in processes:
                    try:
                        psutil.Process(proc['pid']).terminate()
                        print(f"✅ Terminated process {proc['pid']}")
                    except Exception as e:
                        print(f"❌ Failed to terminate process {proc['pid']}: {e}")
            else:
                print(f"❌ Port {port} is in use. Use --force to terminate processes.")
                return False
        else:
            print(f"✅ Port {port} is free")
    
    return True

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Clean up ports for DreamBeesArt')
    parser.add_argument('--ports', nargs='+', type=int, default=[8000, 3000, 8001],
                       help='Ports to check and clean up (default: 8000 3000 8001)')
    parser.add_argument('--force', action='store_true',
                       help='Force kill processes on the ports')
    parser.add_argument('--wait', type=int, default=2,
                       help='Wait time in seconds after killing processes (default: 2)')
    
    args = parser.parse_args()
    
    print("🧹 DreamBeesArt Port Cleanup")
    print("=" * 30)
    
    # Kill processes on specified ports
    success = kill_processes_on_ports(args.ports, force=args.force)
    
    if not success and not args.force:
        print("\n💡 To force kill processes, run:")
        print(f"   python cleanup_ports.py --force --ports {' '.join(map(str, args.ports))}")
        sys.exit(1)
    
    if args.force and args.wait > 0:
        print(f"⏳ Waiting {args.wait} seconds for processes to fully terminate...")
        time.sleep(args.wait)
    
    # Final check
    print("\n🔍 Final port status:")
    for port in args.ports:
        processes = find_processes_on_port(port)
        if processes:
            print(f"❌ Port {port} still in use by {len(processes)} process(es)")
        else:
            print(f"✅ Port {port} is free")
    
    print("\n✅ Port cleanup completed")

if __name__ == "__main__":
    main()
