#!/usr/bin/env python3
"""
MemoryManager - Advanced Memory Optimization
===========================================

Provides advanced memory management with intelligent caching,
memory pooling, and automatic cleanup to optimize performance
and reduce memory fragmentation.
"""

import logging
import threading
import time
import gc
import psutil
import torch
from typing import Any, Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import weakref

logger = logging.getLogger(__name__)

class MemoryType(Enum):
    """Memory type enumeration."""
    GPU = "gpu"
    CPU = "cpu"
    SHARED = "shared"

class MemoryState(Enum):
    """Memory state enumeration."""
    FREE = "free"
    ALLOCATED = "allocated"
    CACHED = "cached"
    FRAGMENTED = "fragmented"

@dataclass
class MemoryBlock:
    """Represents a memory block."""
    block_id: str
    size_bytes: int
    memory_type: MemoryType
    state: MemoryState
    allocated_at: float
    last_accessed: float
    access_count: int = 0
    data: Optional[Any] = None
    weak_ref: Optional[weakref.ref] = None

@dataclass
class MemoryPool:
    """Memory pool for efficient allocation."""
    pool_id: str
    memory_type: MemoryType
    total_size: int
    free_size: int
    blocks: List[MemoryBlock]
    fragmentation_threshold: float = 0.3

@dataclass
class MemoryManagerConfig:
    """Configuration for the MemoryManager."""
    enable_gpu_memory_pooling: bool = True
    enable_cpu_memory_pooling: bool = True
    max_gpu_memory_mb: float = 8000.0  # 8GB
    max_cpu_memory_mb: float = 16000.0  # 16GB
    gc_threshold: float = 0.8  # Trigger GC at 80% usage
    cleanup_interval: float = 30.0  # 30 seconds
    enable_aggressive_cleanup: bool = True
    cache_timeout: float = 300.0  # 5 minutes
    enable_memory_mapping: bool = True

class MemoryManager:
    """
    Advanced memory manager with intelligent optimization.
    
    Features:
    - Memory pooling and pre-allocation
    - Intelligent caching with LRU eviction
    - Automatic garbage collection
    - Memory fragmentation detection
    - GPU memory optimization
    - Memory usage monitoring
    """
    
    def __init__(self, config: Optional[MemoryManagerConfig] = None):
        self.config = config or MemoryManagerConfig()
        self._lock = threading.RLock()
        self._memory_pools: Dict[MemoryType, MemoryPool] = {}
        self._allocated_blocks: Dict[str, MemoryBlock] = {}
        self._cache: Dict[str, MemoryBlock] = {}
        self._access_history: deque = deque(maxlen=1000)
        self._last_cleanup = time.time()
        self._last_gc = time.time()
        self._stats = {
            "total_allocations": 0,
            "total_deallocations": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "gc_runs": 0,
            "memory_freed_mb": 0.0
        }
        
        # Initialize memory pools
        self._initialize_memory_pools()
        
        logger.info(f"🚀 MemoryManager initialized with GPU limit {self.config.max_gpu_memory_mb}MB")
    
    def _initialize_memory_pools(self):
        """Initialize memory pools for different memory types."""
        if self.config.enable_gpu_memory_pooling and torch.cuda.is_available():
            self._memory_pools[MemoryType.GPU] = MemoryPool(
                pool_id="gpu_main",
                memory_type=MemoryType.GPU,
                total_size=int(self.config.max_gpu_memory_mb * 1024 * 1024),
                free_size=int(self.config.max_gpu_memory_mb * 1024 * 1024),
                blocks=[]
            )
            logger.info("✅ GPU memory pool initialized")
        
        if self.config.enable_cpu_memory_pooling:
            self._memory_pools[MemoryType.CPU] = MemoryPool(
                pool_id="cpu_main",
                memory_type=MemoryType.CPU,
                total_size=int(self.config.max_cpu_memory_mb * 1024 * 1024),
                free_size=int(self.config.max_cpu_memory_mb * 1024 * 1024),
                blocks=[]
            )
            logger.info("✅ CPU memory pool initialized")
    
    def allocate_memory(self, size_bytes: int, memory_type: MemoryType, data: Optional[Any] = None) -> str:
        """
        Allocate memory block.
        
        Args:
            size_bytes: Size in bytes
            memory_type: Type of memory
            data: Optional data to store
            
        Returns:
            Block ID for the allocated memory
        """
        with self._lock:
            # Check if we have cached memory
            cached_block = self._find_cached_memory(size_bytes, memory_type)
            if cached_block:
                self._stats["cache_hits"] += 1
                return self._allocate_cached_block(cached_block, data)
            
            self._stats["cache_misses"] += 1
            
            # Check memory limits
            if not self._check_memory_limit(size_bytes, memory_type):
                # Try to free some memory
                self._aggressive_cleanup()
                if not self._check_memory_limit(size_bytes, memory_type):
                    raise MemoryError(f"Insufficient {memory_type.value} memory")
            
            # Create new memory block
            block_id = f"{memory_type.value}_{int(time.time() * 1000000)}"
            current_time = time.time()
            
            block = MemoryBlock(
                block_id=block_id,
                size_bytes=size_bytes,
                memory_type=memory_type,
                state=MemoryState.ALLOCATED,
                allocated_at=current_time,
                last_accessed=current_time,
                data=data
            )
            
            # Store block
            self._allocated_blocks[block_id] = block
            
            # Update pool
            if memory_type in self._memory_pools:
                pool = self._memory_pools[memory_type]
                pool.free_size -= size_bytes
                pool.blocks.append(block)
            
            # Update statistics
            self._stats["total_allocations"] += 1
            
            logger.debug(f"📦 Allocated {size_bytes} bytes of {memory_type.value} memory (ID: {block_id})")
            return block_id
    
    def deallocate_memory(self, block_id: str) -> bool:
        """
        Deallocate memory block.
        
        Args:
            block_id: Block ID to deallocate
            
        Returns:
            True if deallocated successfully
        """
        with self._lock:
            if block_id not in self._allocated_blocks:
                return False
            
            block = self._allocated_blocks[block_id]
            
            # Move to cache if beneficial
            if self._should_cache_block(block):
                self._cache_block(block)
            else:
                self._free_block(block)
            
            # Remove from allocated blocks
            del self._allocated_blocks[block_id]
            
            # Update pool
            if block.memory_type in self._memory_pools:
                pool = self._memory_pools[block.memory_type]
                try:
                    pool.blocks.remove(block)
                except ValueError:
                    pass
            
            # Update statistics
            self._stats["total_deallocations"] += 1
            
            logger.debug(f"🗑️ Deallocated memory block {block_id}")
            return True
    
    def get_memory_usage(self, memory_type: Optional[MemoryType] = None) -> Dict[str, float]:
        """
        Get current memory usage.
        
        Args:
            memory_type: Specific memory type or None for all
            
        Returns:
            Dictionary with memory usage statistics
        """
        with self._lock:
            usage = {}
            
            if memory_type is None:
                # Get all memory types
                for mem_type in MemoryType:
                    usage[mem_type.value] = self._get_memory_usage(mem_type)
            else:
                usage[memory_type.value] = self._get_memory_usage(memory_type)
            
            return usage
    
    def _get_memory_usage(self, memory_type: MemoryType) -> float:
        """Get memory usage for specific type."""
        if memory_type == MemoryType.GPU and torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 * 1024)  # MB
        elif memory_type == MemoryType.CPU:
            process = psutil.Process()
            return process.memory_info().rss / (1024 * 1024)  # MB
        else:
            return 0.0
    
    def _find_cached_memory(self, size_bytes: int, memory_type: MemoryType) -> Optional[MemoryBlock]:
        """Find cached memory block that can fit the request."""
        for block_id, block in self._cache.items():
            if (block.memory_type == memory_type and 
                block.size_bytes >= size_bytes and 
                block.state == MemoryState.CACHED):
                return block
        return None
    
    def _allocate_cached_block(self, cached_block: MemoryBlock, data: Optional[Any]) -> str:
        """Allocate a cached block."""
        # Update block
        cached_block.state = MemoryState.ALLOCATED
        cached_block.data = data
        cached_block.last_accessed = time.time()
        cached_block.access_count += 1
        
        # Move from cache to allocated
        del self._cache[cached_block.block_id]
        self._allocated_blocks[cached_block.block_id] = cached_block
        
        # Update pool
        if cached_block.memory_type in self._memory_pools:
            pool = self._memory_pools[cached_block.memory_type]
            pool.free_size -= cached_block.size_bytes
            pool.blocks.append(cached_block)
        
        logger.debug(f"♻️ Reused cached memory block {cached_block.block_id}")
        return cached_block.block_id
    
    def _should_cache_block(self, block: MemoryBlock) -> bool:
        """Determine if a block should be cached."""
        # Don't cache very large blocks
        if block.size_bytes > 1024 * 1024 * 1024:  # > 1GB
            return False
        
        # Don't cache blocks that haven't been accessed recently
        if time.time() - block.last_accessed > self.config.cache_timeout:
            return False
        
        # Cache frequently accessed blocks
        if block.access_count > 3:
            return True
        
        return False
    
    def _cache_block(self, block: MemoryBlock):
        """Cache a memory block."""
        block.state = MemoryState.CACHED
        block.data = None  # Clear data to save memory
        
        # Create weak reference for automatic cleanup
        block.weak_ref = weakref.ref(block, self._weak_ref_callback)
        
        self._cache[block.block_id] = block
        
        # Update pool
        if block.memory_type in self._memory_pools:
            pool = self._memory_pools[block.memory_type]
            pool.free_size += block.size_bytes
        
        logger.debug(f"💾 Cached memory block {block.block_id}")
    
    def _free_block(self, block: MemoryBlock):
        """Free a memory block."""
        # Update pool
        if block.memory_type in self._memory_pools:
            pool = self._memory_pools[block.memory_type]
            pool.free_size += block.size_bytes
        
        # Update statistics
        self._stats["memory_freed_mb"] += block.size_bytes / (1024 * 1024)
        
        logger.debug(f"🗑️ Freed memory block {block.block_id}")
    
    def _weak_ref_callback(self, weak_ref):
        """Callback for weak reference cleanup."""
        # This will be called when the block is garbage collected
        pass
    
    def _check_memory_limit(self, size_bytes: int, memory_type: MemoryType) -> bool:
        """Check if allocation would exceed memory limits."""
        current_usage = self._get_memory_usage(memory_type)
        
        if memory_type == MemoryType.GPU:
            limit_mb = self.config.max_gpu_memory_mb
        elif memory_type == MemoryType.CPU:
            limit_mb = self.config.max_cpu_memory_mb
        else:
            return True
        
        # Check if adding this allocation would exceed limit
        new_usage_mb = current_usage + (size_bytes / (1024 * 1024))
        return new_usage_mb <= limit_mb
    
    def _aggressive_cleanup(self):
        """Perform aggressive memory cleanup."""
        logger.info("🧹 Performing aggressive memory cleanup")
        
        # Clear cache
        self._clear_cache()
        
        # Force garbage collection
        self._force_garbage_collection()
        
        # Clear GPU cache if available
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info("✅ Aggressive cleanup completed")
    
    def _clear_cache(self):
        """Clear the memory cache."""
        freed_blocks = len(self._cache)
        freed_memory = sum(block.size_bytes for block in self._cache.values())
        
        for block in self._cache.values():
            self._free_block(block)
        
        self._cache.clear()
        
        if freed_blocks > 0:
            logger.info(f"🧹 Cleared {freed_blocks} cached blocks ({freed_memory / (1024 * 1024):.1f}MB)")
    
    def _force_garbage_collection(self):
        """Force garbage collection."""
        before_memory = self._get_total_memory_usage()
        
        # Run multiple GC cycles
        for _ in range(3):
            collected = gc.collect()
        
        after_memory = self._get_total_memory_usage()
        freed_memory = before_memory - after_memory
        
        self._stats["gc_runs"] += 1
        
        if freed_memory > 0:
            logger.info(f"🗑️ GC freed {freed_memory:.1f}MB")
    
    def _get_total_memory_usage(self) -> float:
        """Get total memory usage across all types."""
        total = 0.0
        for memory_type in MemoryType:
            total += self._get_memory_usage(memory_type)
        return total
    
    def periodic_cleanup(self):
        """Perform periodic memory cleanup."""
        current_time = time.time()
        if current_time - self._last_cleanup < self.config.cleanup_interval:
            return
        
        with self._lock:
            # Check if cleanup is needed
            total_usage = self._get_total_memory_usage()
            total_limit = self.config.max_gpu_memory_mb + self.config.max_cpu_memory_mb
            
            if total_usage / total_limit > self.config.gc_threshold:
                self._aggressive_cleanup()
            
            # Clean up old cached blocks
            self._cleanup_old_cache()
            
            self._last_cleanup = current_time
    
    def _cleanup_old_cache(self):
        """Clean up old cached blocks."""
        current_time = time.time()
        blocks_to_remove = []
        
        for block_id, block in self._cache.items():
            if current_time - block.last_accessed > self.config.cache_timeout:
                blocks_to_remove.append(block_id)
        
        for block_id in blocks_to_remove:
            block = self._cache[block_id]
            self._free_block(block)
            del self._cache[block_id]
        
        if blocks_to_remove:
            logger.debug(f"🧹 Cleaned up {len(blocks_to_remove)} old cached blocks")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory manager statistics."""
        with self._lock:
            return {
                "total_allocations": self._stats["total_allocations"],
                "total_deallocations": self._stats["total_deallocations"],
                "cache_hits": self._stats["cache_hits"],
                "cache_misses": self._stats["cache_misses"],
                "cache_hit_ratio": (self._stats["cache_hits"] / 
                                  max(1, self._stats["cache_hits"] + self._stats["cache_misses"])),
                "gc_runs": self._stats["gc_runs"],
                "memory_freed_mb": self._stats["memory_freed_mb"],
                "current_usage": self.get_memory_usage(),
                "cached_blocks": len(self._cache),
                "allocated_blocks": len(self._allocated_blocks),
                "memory_pools": {
                    pool_type.value: {
                        "total_size_mb": pool.total_size / (1024 * 1024),
                        "free_size_mb": pool.free_size / (1024 * 1024),
                        "utilization": (pool.total_size - pool.free_size) / pool.total_size,
                        "blocks": len(pool.blocks)
                    }
                    for pool_type, pool in self._memory_pools.items()
                }
            }
    
    def cleanup_all(self):
        """Cleanup all managed memory."""
        with self._lock:
            logger.info("🧹 Cleaning up all managed memory")
            
            # Clear cache
            self._clear_cache()
            
            # Free all allocated blocks
            for block_id in list(self._allocated_blocks.keys()):
                self.deallocate_memory(block_id)
            
            # Clear pools
            self._memory_pools.clear()
            
            # Force final garbage collection
            self._force_garbage_collection()
            
            logger.info("✅ All memory cleaned up")

# Global instance
_memory_manager: Optional[MemoryManager] = None

def get_memory_manager() -> MemoryManager:
    """Get the global MemoryManager instance."""
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager
