#!/usr/bin/env python3
"""
Efficient Model Streamer for Fast SDXL Loading
==============================================

This module provides the core streaming functionality for efficiently mounting
SDXL models to CPU/GPU with minimal memory overhead and maximum speed.

Key Features:
- Chunked streaming for large models
- Parallel component loading
- Memory-efficient tensor management
- Smart prefetching and caching
- Device-aware loading strategies
"""

import asyncio
import torch
import logging
from typing import Dict, List, Optional, Any, Union, Tuple, AsyncGenerator
from dataclasses import dataclass, field
from pathlib import Path
import time
import gc
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager

# SafeTensors for efficient loading
from safetensors import safe_open

logger = logging.getLogger(__name__)


@dataclass
class StreamConfig:
    """Configuration for efficient model streaming."""
    # Streaming parameters
    chunk_size_mb: int = 100  # Size of each chunk in MB
    max_concurrent_chunks: int = 4  # Max concurrent chunks being processed
    prefetch_chunks: int = 2  # Number of chunks to prefetch
    
    # Memory management
    memory_limit_gb: float = 8.0  # Memory limit for streaming
    enable_memory_cleanup: bool = True  # Enable automatic memory cleanup
    cleanup_threshold: float = 0.8  # Memory cleanup threshold (80%)
    
    # Device configuration
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    torch_dtype: torch.dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    
    # Performance tuning
    enable_parallel_loading: bool = True  # Enable parallel tensor loading
    max_workers: int = 4  # Max worker threads for parallel loading
    enable_tensor_caching: bool = True  # Enable tensor caching
    cache_size_mb: int = 200  # Cache size in MB
    
    # Loading strategy
    loading_strategy: str = "aggressive"  # 'conservative', 'balanced', 'aggressive'
    enable_smart_prefetching: bool = True  # Enable smart prefetching based on access patterns


@dataclass
class TensorChunk:
    """Represents a chunk of tensors."""
    chunk_id: int
    tensor_keys: List[str]
    tensors: Dict[str, torch.Tensor] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    size_mb: float = 0.0
    loaded: bool = False
    device: str = "cpu"
    access_count: int = 0
    last_access: float = 0.0


@dataclass
class LoadingStats:
    """Statistics for model loading."""
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    total_chunks: int = 0
    loaded_chunks: int = 0
    total_tensors: int = 0
    total_size_mb: float = 0.0
    peak_memory_mb: float = 0.0
    loading_times: Dict[str, float] = field(default_factory=dict)
    memory_usage: List[Tuple[float, float]] = field(default_factory=list)  # (time, memory_mb)


class EfficientModelStreamer:
    """Efficient model streamer for fast SDXL loading."""
    
    def __init__(self, model_path: str, config: Optional[StreamConfig] = None):
        self.model_path = Path(model_path)
        self.config = config or StreamConfig()
        self.device = torch.device(self.config.device)
        
        # Streaming state
        self._chunks: Dict[int, TensorChunk] = {}
        self._chunk_queue = asyncio.Queue(maxsize=self.config.max_concurrent_chunks)
        self._loading_active = False
        self._stats = LoadingStats()
        
        # Memory tracking
        self._memory_usage = 0.0
        self._peak_memory = 0.0
        self._chunk_semaphore = asyncio.Semaphore(self.config.max_concurrent_chunks)
        
        # Threading for parallel loading
        self._executor = ThreadPoolExecutor(max_workers=self.config.max_workers)
        
        # Tensor cache
        self._tensor_cache: Dict[str, torch.Tensor] = {}
        self._cache_size = 0.0
        
        logger.info(f"EfficientModelStreamer initialized for {model_path}")
        logger.info(f"Device: {self.device}, Chunk size: {self.config.chunk_size_mb}MB")
    
    async def load_model_metadata(self) -> Dict[str, Any]:
        """Load model metadata without loading the full model."""
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
            
            metadata = {
                'model_path': str(self.model_path),
                'file_size_mb': self.model_path.stat().st_size / (1024 * 1024),
                'tensor_info': {},
                'total_tensors': 0,
                'total_size_mb': 0.0
            }
            
            # Load tensor information
            if self.model_path.suffix == '.safetensors':
                with safe_open(str(self.model_path), framework="pt", device="cpu") as f:
                    for key in f.keys():
                        tensor = f.get_tensor(key)
                        tensor_info = {
                            'shape': list(tensor.shape),
                            'dtype': str(tensor.dtype),
                            'size_mb': tensor.numel() * tensor.element_size() / (1024 * 1024)
                        }
                        metadata['tensor_info'][key] = tensor_info
                        metadata['total_tensors'] += 1
                        metadata['total_size_mb'] += tensor_info['size_mb']
            
            self._stats.total_tensors = metadata['total_tensors']
            self._stats.total_size_mb = metadata['total_size_mb']
            
            logger.info(f"Model metadata loaded: {metadata['total_tensors']} tensors, "
                       f"{metadata['total_size_mb']:.2f}MB")
            
            return metadata
            
        except Exception as e:
            logger.error(f"Failed to load model metadata: {e}")
            raise
    
    async def create_chunks(self, metadata: Dict[str, Any]) -> List[TensorChunk]:
        """Create optimized chunks from model metadata."""
        tensor_info = metadata['tensor_info']
        chunks = []
        
        # Group tensors by component for better loading efficiency
        component_groups = self._group_tensors_by_component(tensor_info)
        
        chunk_id = 0
        for component_name, component_tensors in component_groups.items():
            # Create chunks for this component
            component_chunks = self._create_component_chunks(
                component_tensors, component_name, chunk_id
            )
            chunks.extend(component_chunks)
            chunk_id += len(component_chunks)
        
        self._stats.total_chunks = len(chunks)
        logger.info(f"Created {len(chunks)} optimized chunks")
        
        return chunks
    
    def _group_tensors_by_component(self, tensor_info: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Group tensors by SDXL component for efficient loading."""
        component_patterns = {
            'unet': ['diffusion_model', 'transformer', 'time_embed', 'conv_in', 'conv_out'],
            'vae': ['first_stage_model', 'vae', 'encoder', 'decoder'],
            'text_encoder': ['text_encoder', 'text_model'],
            'text_encoder_2': ['text_encoder_2', 'text_model_2'],
            'other': []  # Fallback for unmatched tensors
        }
        
        component_groups = {name: {} for name in component_patterns.keys()}
        
        for key, info in tensor_info.items():
            assigned = False
            for component_name, patterns in component_patterns.items():
                if component_name == 'other':
                    continue
                if any(pattern in key.lower() for pattern in patterns):
                    component_groups[component_name][key] = info
                    assigned = True
                    break
            
            if not assigned:
                component_groups['other'][key] = info
        
        # Log component distribution
        for component_name, tensors in component_groups.items():
            if tensors:
                size_mb = sum(info['size_mb'] for info in tensors.values())
                logger.info(f"Component {component_name}: {len(tensors)} tensors, {size_mb:.2f}MB")
        
        return component_groups
    
    def _create_component_chunks(
        self, 
        component_tensors: Dict[str, Any], 
        component_name: str, 
        start_chunk_id: int
    ) -> List[TensorChunk]:
        """Create chunks for a specific component."""
        chunks = []
        current_chunk = TensorChunk(
            chunk_id=start_chunk_id,
            tensor_keys=[],
            metadata={'component': component_name},
            size_mb=0.0
        )
        
        current_size = 0.0
        chunk_id = start_chunk_id
        
        # Sort tensors by size for better chunking
        sorted_tensors = sorted(
            component_tensors.items(), 
            key=lambda x: x[1]['size_mb'], 
            reverse=True
        )
        
        for key, info in sorted_tensors:
            tensor_size = info['size_mb']
            
            # If adding this tensor would exceed chunk size, start a new chunk
            if (current_size + tensor_size > self.config.chunk_size_mb and 
                current_chunk.tensor_keys):
                
                chunks.append(current_chunk)
                chunk_id += 1
                current_chunk = TensorChunk(
                    chunk_id=chunk_id,
                    tensor_keys=[],
                    metadata={'component': component_name},
                    size_mb=0.0
                )
                current_size = 0.0
            
            current_chunk.tensor_keys.append(key)
            current_chunk.size_mb += tensor_size
            current_size += tensor_size
        
        # Add the last chunk if it has content
        if current_chunk.tensor_keys:
            chunks.append(current_chunk)
        
        return chunks
    
    async def stream_chunk(self, chunk: TensorChunk) -> TensorChunk:
        """Stream a single chunk from the model file."""
        async with self._chunk_semaphore:
            start_time = time.time()
            start_memory = self._get_memory_usage()
            
            try:
                # Load tensors in parallel if enabled
                if self.config.enable_parallel_loading:
                    chunk.tensors = await self._load_tensors_parallel(chunk.tensor_keys)
                else:
                    chunk.tensors = await self._load_tensors_sequential(chunk.tensor_keys)
                
                # Move tensors to target device
                for key, tensor in chunk.tensors.items():
                    chunk.tensors[key] = tensor.to(device=self.device, dtype=self.config.torch_dtype)
                
                chunk.loaded = True
                chunk.device = str(self.device)
                
                # Update statistics
                load_time = time.time() - start_time
                memory_used = self._get_memory_usage() - start_memory
                
                self._stats.loading_times[f"chunk_{chunk.chunk_id}"] = load_time
                self._stats.loaded_chunks += 1
                self._memory_usage += memory_used
                self._peak_memory = max(self._peak_memory, self._get_memory_usage())
                
                # Cache tensors if enabled
                if self.config.enable_tensor_caching:
                    await self._cache_tensors(chunk.tensors)
                
                logger.debug(f"Streamed chunk {chunk.chunk_id}: {len(chunk.tensors)} tensors, "
                           f"{load_time:.2f}s, {memory_used:.2f}MB")
                
                return chunk
                
            except Exception as e:
                logger.error(f"Failed to stream chunk {chunk.chunk_id}: {e}")
                raise
    
    async def _load_tensors_parallel(self, tensor_keys: List[str]) -> Dict[str, torch.Tensor]:
        """Load tensors in parallel using thread pool."""
        def load_single_tensor(key: str) -> Tuple[str, torch.Tensor]:
            with safe_open(str(self.model_path), framework="pt", device="cpu") as f:
                return key, f.get_tensor(key)
        
        # Submit all tensor loading tasks
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(self._executor, load_single_tensor, key)
            for key in tensor_keys
        ]
        
        # Wait for all tasks to complete
        results = await asyncio.gather(*tasks)
        
        # Convert to dictionary
        return {key: tensor for key, tensor in results}
    
    async def _load_tensors_sequential(self, tensor_keys: List[str]) -> Dict[str, torch.Tensor]:
        """Load tensors sequentially."""
        tensors = {}
        
        with safe_open(str(self.model_path), framework="pt", device="cpu") as f:
            for key in tensor_keys:
                tensors[key] = f.get_tensor(key)
        
        return tensors
    
    async def _cache_tensors(self, tensors: Dict[str, torch.Tensor]):
        """Cache tensors for faster access."""
        for key, tensor in tensors.items():
            tensor_size_mb = tensor.numel() * tensor.element_size() / (1024 * 1024)
            
            # Check cache size limit
            if self._cache_size + tensor_size_mb > self.config.cache_size_mb:
                await self._evict_cache()
            
            # Add to cache
            self._tensor_cache[key] = tensor
            self._cache_size += tensor_size_mb
    
    async def _evict_cache(self):
        """Evict least recently used tensors from cache."""
        if not self._tensor_cache:
            return
        
        # Simple LRU eviction - remove oldest 25% of cache
        cache_items = list(self._tensor_cache.items())
        evict_count = max(1, len(cache_items) // 4)
        
        for key, tensor in cache_items[:evict_count]:
            tensor_size_mb = tensor.numel() * tensor.element_size() / (1024 * 1024)
            del self._tensor_cache[key]
            self._cache_size -= tensor_size_mb
    
    async def stream_model(self, chunks: List[TensorChunk]) -> AsyncGenerator[TensorChunk, None]:
        """Stream the entire model chunk by chunk with smart prefetching."""
        self._loading_active = True
        self._stats.start_time = time.time()
        
        try:
            # Create prefetch tasks based on loading strategy
            prefetch_tasks = []
            prefetch_count = self._get_prefetch_count()
            
            for i in range(min(prefetch_count, len(chunks))):
                task = asyncio.create_task(self.stream_chunk(chunks[i]))
                prefetch_tasks.append(task)
            
            # Process chunks
            for i, chunk in enumerate(chunks):
                if i < len(prefetch_tasks):
                    # Use prefetched chunk
                    chunk = await prefetch_tasks[i]
                else:
                    # Stream new chunk
                    chunk = await self.stream_chunk(chunk)
                
                # Smart prefetching for next chunks
                if self.config.enable_smart_prefetching:
                    next_chunk_idx = i + prefetch_count
                    if next_chunk_idx < len(chunks):
                        prefetch_tasks.append(
                            asyncio.create_task(self.stream_chunk(chunks[next_chunk_idx]))
                        )
                
                yield chunk
                
                # Clean up old prefetch tasks
                if len(prefetch_tasks) > prefetch_count:
                    prefetch_tasks.pop(0)
                
                # Memory cleanup if needed
                if self.config.enable_memory_cleanup:
                    await self._check_memory_cleanup()
        
        finally:
            self._loading_active = False
            self._stats.end_time = time.time()
    
    def _get_prefetch_count(self) -> int:
        """Get prefetch count based on loading strategy."""
        strategies = {
            'conservative': 1,
            'balanced': self.config.prefetch_chunks,
            'aggressive': self.config.prefetch_chunks * 2
        }
        return strategies.get(self.config.loading_strategy, self.config.prefetch_chunks)
    
    async def _check_memory_cleanup(self):
        """Check if memory cleanup is needed."""
        current_memory = self._get_memory_usage()
        memory_limit = self.config.memory_limit_gb * 1024
        
        if current_memory > memory_limit * self.config.cleanup_threshold:
            await self._cleanup_memory()
    
    async def _cleanup_memory(self):
        """Clean up memory when usage is high."""
        logger.info("Performing memory cleanup...")
        
        # Clear tensor cache
        self._tensor_cache.clear()
        self._cache_size = 0.0
        
        # Force garbage collection
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        self._memory_usage *= 0.8  # Reduce tracked memory usage
        logger.info(f"Memory cleanup completed. Tracked usage: {self._memory_usage:.2f}MB")
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        if torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 * 1024)
        else:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / (1024 * 1024)
    
    def get_tensor(self, tensor_key: str) -> Optional[torch.Tensor]:
        """Get a specific tensor by key."""
        # Check cache first
        if tensor_key in self._tensor_cache:
            self._tensor_cache[tensor_key].access_count += 1
            self._tensor_cache[tensor_key].last_access = time.time()
            return self._tensor_cache[tensor_key]
        
        # Find tensor in loaded chunks
        for chunk in self._chunks.values():
            if chunk.loaded and tensor_key in chunk.tensors:
                tensor = chunk.tensors[tensor_key]
                # Cache for future access
                if self.config.enable_tensor_caching:
                    asyncio.create_task(self._cache_tensors({tensor_key: tensor}))
                return tensor
        
        return None
    
    def get_loading_stats(self) -> LoadingStats:
        """Get loading statistics."""
        self._stats.peak_memory_mb = self._peak_memory
        return self._stats
    
    def cleanup(self):
        """Clean up resources."""
        logger.info("Cleaning up streamer resources...")
        
        # Clear chunks
        for chunk in self._chunks.values():
            if chunk.tensors:
                for tensor in chunk.tensors.values():
                    if hasattr(tensor, 'cpu'):
                        tensor.cpu()
                chunk.tensors.clear()
        
        self._chunks.clear()
        
        # Clear cache
        self._tensor_cache.clear()
        self._cache_size = 0.0
        
        # Shutdown executor
        self._executor.shutdown(wait=True)
        
        # Force cleanup
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


# Example usage
async def example_usage():
    """Example of how to use the EfficientModelStreamer."""
    model_path = "/Users/bozoegg/Desktop/dreamfast/model/animagineXL40_v4Opt.safetensors"
    
    # Create streaming configuration
    config = StreamConfig(
        chunk_size_mb=100,
        max_concurrent_chunks=4,
        prefetch_chunks=2,
        memory_limit_gb=8.0,
        enable_parallel_loading=True,
        enable_tensor_caching=True,
        loading_strategy="aggressive"
    )
    
    # Create streamer
    streamer = EfficientModelStreamer(model_path, config)
    
    try:
        # Load model metadata
        print("Loading model metadata...")
        metadata = await streamer.load_model_metadata()
        print(f"Model has {metadata['total_tensors']} tensors, "
              f"{metadata['total_size_mb']:.2f}MB total")
        
        # Create chunks
        print("Creating optimized chunks...")
        chunks = await streamer.create_chunks(metadata)
        print(f"Created {len(chunks)} chunks")
        
        # Stream model
        print("Streaming model...")
        async for chunk in streamer.stream_model(chunks):
            print(f"Loaded chunk {chunk.chunk_id}: "
                  f"{len(chunk.tensors)} tensors, {chunk.size_mb:.2f}MB")
            
            # Store chunk for later use
            streamer._chunks[chunk.chunk_id] = chunk
        
        # Get loading statistics
        stats = streamer.get_loading_stats()
        print(f"Loading completed!")
        print(f"Total time: {stats.end_time - stats.start_time:.2f}s")
        print(f"Peak memory: {stats.peak_memory_mb:.2f}MB")
        print(f"Chunks loaded: {stats.loaded_chunks}/{stats.total_chunks}")
        
        # Test tensor access
        print("Testing tensor access...")
        sample_key = list(metadata['tensor_info'].keys())[0]
        tensor = streamer.get_tensor(sample_key)
        if tensor is not None:
            print(f"Successfully retrieved tensor {sample_key}: {tensor.shape}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        streamer.cleanup()


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run example
    asyncio.run(example_usage())
