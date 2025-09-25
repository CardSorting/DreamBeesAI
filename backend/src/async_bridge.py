#!/usr/bin/env python3
"""
AsyncBridge - Efficient Async/Sync Bridge
=========================================

Handles the efficient conversion between async and sync contexts
to eliminate the performance overhead of creating new event loops.
"""

import asyncio
import logging
import threading
import time
from typing import Any, Callable, Optional, Dict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class ExecutionMode(Enum):
    """Execution mode for async operations."""
    SHARED_LOOP = "shared_loop"
    THREAD_ISOLATED = "thread_isolated"
    DEDICATED_LOOP = "dedicated_loop"

@dataclass
class AsyncBridgeConfig:
    """Configuration for the AsyncBridge."""
    max_workers: int = 4
    execution_mode: ExecutionMode = ExecutionMode.SHARED_LOOP
    enable_loop_caching: bool = True
    loop_timeout: float = 30.0
    cleanup_interval: float = 60.0

class AsyncBridge:
    """
    Efficient bridge between async and sync contexts.
    
    Eliminates the overhead of creating new event loops by:
    1. Sharing event loops across threads
    2. Caching loops for reuse
    3. Intelligent loop management
    4. Automatic cleanup
    """
    
    def __init__(self, config: Optional[AsyncBridgeConfig] = None):
        self.config = config or AsyncBridgeConfig()
        self._shared_loop: Optional[asyncio.AbstractEventLoop] = None
        self._loop_lock = threading.RLock()
        self._loop_thread: Optional[threading.Thread] = None
        self._executor = ThreadPoolExecutor(max_workers=self.config.max_workers)
        self._loop_cache: Dict[int, asyncio.AbstractEventLoop] = {}
        self._last_cleanup = time.time()
        self._running = False
        
        logger.info(f"🚀 AsyncBridge initialized with {self.config.max_workers} workers")
        logger.info(f"📋 Execution mode: {self.config.execution_mode.value}")
    
    def start(self):
        """Start the async bridge."""
        with self._loop_lock:
            if self._running:
                return
                
            self._running = True
            
            if self.config.execution_mode == ExecutionMode.SHARED_LOOP:
                self._start_shared_loop()
                
            logger.info("✅ AsyncBridge started")
    
    def stop(self):
        """Stop the async bridge and cleanup resources."""
        with self._loop_lock:
            if not self._running:
                return
                
            self._running = False
            
            # Stop shared loop
            if self._shared_loop and not self._shared_loop.is_closed():
                self._shared_loop.call_soon_threadsafe(self._shared_loop.stop)
                
            if self._loop_thread:
                self._loop_thread.join(timeout=5.0)
            
            # Cleanup cached loops
            self._cleanup_loop_cache()
            
            # Shutdown executor
            self._executor.shutdown(wait=True)
            
            logger.info("✅ AsyncBridge stopped")
    
    def _start_shared_loop(self):
        """Start a shared event loop in a dedicated thread."""
        def run_loop():
            self._shared_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._shared_loop)
            try:
                self._shared_loop.run_forever()
            except Exception as e:
                logger.error(f"❌ Shared loop error: {e}")
            finally:
                self._shared_loop.close()
        
        self._loop_thread = threading.Thread(target=run_loop, daemon=True, name="AsyncBridge-Loop")
        self._loop_thread.start()
        
        # Wait for loop to be ready
        timeout = 5.0
        start_time = time.time()
        while self._shared_loop is None and (time.time() - start_time) < timeout:
            time.sleep(0.01)
        
        if self._shared_loop is None:
            raise RuntimeError("Failed to start shared event loop")
        
        logger.info("✅ Shared event loop started")
    
    def run_async(self, coro: Callable, *args, **kwargs) -> Any:
        """
        Run an async coroutine efficiently from sync context.
        
        Args:
            coro: Async coroutine function
            *args: Arguments for the coroutine
            **kwargs: Keyword arguments for the coroutine
            
        Returns:
            Result of the coroutine execution
        """
        if not self._running:
            raise RuntimeError("AsyncBridge not started")
        
        # Cleanup cache periodically
        self._periodic_cleanup()
        
        if self.config.execution_mode == ExecutionMode.SHARED_LOOP:
            return self._run_with_shared_loop(coro, *args, **kwargs)
        elif self.config.execution_mode == ExecutionMode.THREAD_ISOLATED:
            return self._run_thread_isolated(coro, *args, **kwargs)
        else:
            return self._run_dedicated_loop(coro, *args, **kwargs)
    
    def _run_with_shared_loop(self, coro: Callable, *args, **kwargs) -> Any:
        """Run coroutine using the shared event loop."""
        if not self._shared_loop or self._shared_loop.is_closed():
            raise RuntimeError("Shared loop not available")
        
        # Create future for result
        future = asyncio.run_coroutine_threadsafe(
            coro(*args, **kwargs), 
            self._shared_loop
        )
        
        try:
            return future.result(timeout=self.config.loop_timeout)
        except asyncio.TimeoutError:
            future.cancel()
            raise RuntimeError(f"Async operation timed out after {self.config.loop_timeout}s")
        except Exception as e:
            future.cancel()
            raise
    
    def _run_thread_isolated(self, coro: Callable, *args, **kwargs) -> Any:
        """Run coroutine in thread-isolated context."""
        def run_in_thread():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(coro(*args, **kwargs))
            finally:
                loop.close()
        
        future = self._executor.submit(run_in_thread)
        return future.result(timeout=self.config.loop_timeout)
    
    def _run_dedicated_loop(self, coro: Callable, *args, **kwargs) -> Any:
        """Run coroutine with a dedicated loop (cached)."""
        thread_id = threading.get_ident()
        
        # Check cache first
        if self.config.enable_loop_caching and thread_id in self._loop_cache:
            loop = self._loop_cache[thread_id]
            if not loop.is_closed():
                try:
                    return loop.run_until_complete(coro(*args, **kwargs))
                except RuntimeError:
                    # Loop is closed, remove from cache
                    del self._loop_cache[thread_id]
        
        # Create new loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(coro(*args, **kwargs))
            
            # Cache the loop if enabled
            if self.config.enable_loop_caching:
                self._loop_cache[thread_id] = loop
                
            return result
        except Exception:
            loop.close()
            raise
    
    def _periodic_cleanup(self):
        """Perform periodic cleanup of resources."""
        current_time = time.time()
        if current_time - self._last_cleanup > self.config.cleanup_interval:
            self._cleanup_loop_cache()
            self._last_cleanup = current_time
    
    def _cleanup_loop_cache(self):
        """Cleanup cached loops that are no longer valid."""
        if not self._loop_cache:
            return
            
        closed_loops = []
        for thread_id, loop in self._loop_cache.items():
            if loop.is_closed():
                closed_loops.append(thread_id)
        
        for thread_id in closed_loops:
            del self._loop_cache[thread_id]
        
        if closed_loops:
            logger.debug(f"🧹 Cleaned up {len(closed_loops)} closed loops")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        return {
            "running": self._running,
            "execution_mode": self.config.execution_mode.value,
            "cached_loops": len(self._loop_cache),
            "shared_loop_active": self._shared_loop is not None and not self._shared_loop.is_closed(),
            "executor_workers": self.config.max_workers,
            "last_cleanup": self._last_cleanup
        }

# Global instance for easy access
_bridge_instance: Optional[AsyncBridge] = None

def get_async_bridge() -> AsyncBridge:
    """Get the global AsyncBridge instance."""
    global _bridge_instance
    if _bridge_instance is None:
        _bridge_instance = AsyncBridge()
    return _bridge_instance

def start_async_bridge(config: Optional[AsyncBridgeConfig] = None):
    """Start the global AsyncBridge."""
    global _bridge_instance
    if _bridge_instance is None:
        _bridge_instance = AsyncBridge(config)
    _bridge_instance.start()

def stop_async_bridge():
    """Stop the global AsyncBridge."""
    global _bridge_instance
    if _bridge_instance is not None:
        _bridge_instance.stop()
        _bridge_instance = None
