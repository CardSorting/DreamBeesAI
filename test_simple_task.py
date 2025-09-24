#!/usr/bin/env python3
"""
Simple test task for Huey consumer
"""

from huey_config import huey, task

@task()
def simple_test_task(message):
    """Simple test task that just prints a message."""
    print(f"✅ Simple test task executed: {message}")
    return f"Task completed: {message}"

if __name__ == "__main__":
    # Submit a simple task
    result = simple_test_task("Hello from Huey!")
    print(f"Task submitted: {result}")
    
    # Check if it's in the queue
    print(f"Pending tasks: {len(huey.pending())}")
