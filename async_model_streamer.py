#!/usr/bin/env python3
"""
Async Model Streamer for SDXL Models
====================================

This module provides async streaming capabilities for loading and processing
large SDXL models in chunks, enabling efficient memory usage and parallel processing.
"""

import asyncio
import aiofiles
import torch
import torch.nn as nn
from typing import Dict, List, Optional, AsyncGenerator, Tuple, Any
from dataclasses import dataclass
from pathlib import Path
import time
import gc
from contextlib import asynccontextmanager
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class StreamConfig:
    """Configuration for model streaming."""
    chunk_size_mb: int = 100  # Size of each chunk in MB
    max_concurrent_chunks: int = 4  # Maximum concurrent chunks being processed
    prefetch_chunks: int = 2  # Number of chunks to prefetch
    memory_limit_gb: float = 8.0  # Memory limit for streaming
    device: str = "cuda" if torch.cuda.is_available() else "cpu"
    enable_compression: bool = True  # Enable chunk compression
    compression_level: int = 6  # Compression level (1-9)


@dataclass
class ModelChunk:
    """Represents a chunk of the model."""
    chunk_id: int
    tensor_keys: List[str]
    tensors: Dict[str, torch.Tensor]
    metadata: Dict[str, Any]
    size_mb: float
    processed: bool = False


class AsyncModelStreamer:
    """Async model streamer for SDXL models."""
    
    def __init__(self, model_path: str, config: Optional[StreamConfig] = None):
        self.model_path = Path(model_path)
        self.config = config or StreamConfig()
        self.device = torch.device(self.config.device)
        self._chunk_queue = asyncio.Queue(maxsize=self.config.max_concurrent_chunks)
        self._processed_chunks = {}
        self._total_chunks = 0
        self._current_chunk = 0
        self._streaming_active = False
        
        # Memory tracking
        self._memory_usage = 0.0
        self._chunk_semaphore = asyncio.Semaphore(self.config.max_concurrent_chunks)
        
        logger.info(f"AsyncModelStreamer initialized for {model_path}")
        logger.info(f"Device: {self.device}, Chunk size: {self.config.chunk_size_mb}MB")
    
    async def load_model_metadata(self) -> Dict[str, Any]:
        """Load model metadata without loading the full model."""
        try:
            if self.model_path.suffix == '.safetensors':
                from safetensors import safe_open
                
                metadata = {}
                tensor_info = {}
                
                with safe_open(str(self.model_path), framework="pt", device="cpu") as f:
                    for key in f.keys():
                        tensor = f.get_tensor(key)
                        tensor_info[key] = {
                            'shape': list(tensor.shape),
                            'dtype': str(tensor.dtype),
                            'size_mb': tensor.numel() * tensor.element_size() / (1024 * 1024)
                        }
                
                metadata['tensor_info'] = tensor_info
                metadata['total_tensors'] = len(tensor_info)
                metadata['total_size_mb'] = sum(info['size_mb'] for info in tensor_info.values())
                
                return metadata
                
            else:
                # For other formats, load state dict to get metadata
                state_dict = torch.load(str(self.model_path), map_location='cpu')
                metadata = {
                    'tensor_info': {
                        key: {
                            'shape': list(tensor.shape),
                            'dtype': str(tensor.dtype),
                            'size_mb': tensor.numel() * tensor.element_size() / (1024 * 1024)
                        }
                        for key, tensor in state_dict.items()
                        if isinstance(tensor, torch.Tensor)
                    },
                    'total_tensors': len(state_dict),
                    'total_size_mb': sum(
                        tensor.numel() * tensor.element_size() / (1024 * 1024)
                        for tensor in state_dict.values()
                        if isinstance(tensor, torch.Tensor)
                    )
                }
                return metadata
                
        except Exception as e:
            logger.error(f"Failed to load model metadata: {e}")
            raise
    
    async def create_chunks(self, metadata: Dict[str, Any]) -> List[ModelChunk]:
        """Create chunks from model metadata."""
        tensor_info = metadata['tensor_info']
        chunks = []
        current_chunk = ModelChunk(
            chunk_id=0,
            tensor_keys=[],
            tensors={},
            metadata={},
            size_mb=0.0
        )
        
        current_size = 0.0
        chunk_id = 0
        
        for key, info in tensor_info.items():
            tensor_size = info['size_mb']
            
            # If adding this tensor would exceed chunk size, start a new chunk
            if (current_size + tensor_size > self.config.chunk_size_mb and 
                current_chunk.tensor_keys):
                
                chunks.append(current_chunk)
                chunk_id += 1
                current_chunk = ModelChunk(
                    chunk_id=chunk_id,
                    tensor_keys=[],
                    tensors={},
                    metadata={},
                    size_mb=0.0
                )
                current_size = 0.0
            
            current_chunk.tensor_keys.append(key)
            current_chunk.size_mb += tensor_size
            current_size += tensor_size
        
        # Add the last chunk if it has content
        if current_chunk.tensor_keys:
            chunks.append(current_chunk)
        
        self._total_chunks = len(chunks)
        logger.info(f"Created {len(chunks)} chunks from model")
        
        return chunks
    
    async def stream_chunk(self, chunk: ModelChunk) -> ModelChunk:
        """Stream a single chunk from the model file."""
        async with self._chunk_semaphore:
            try:
                if self.model_path.suffix == '.safetensors':
                    from safetensors import safe_open
                    
                    chunk.tensors = {}
                    with safe_open(str(self.model_path), framework="pt", device="cpu") as f:
                        for key in chunk.tensor_keys:
                            tensor = f.get_tensor(key)
                            # Move to target device
                            chunk.tensors[key] = tensor.to(self.device)
                
                else:
                    # For other formats, load the full state dict and extract chunks
                    # This is less efficient but works for all formats
                    state_dict = torch.load(str(self.model_path), map_location=self.device)
                    chunk.tensors = {
                        key: state_dict[key] 
                        for key in chunk.tensor_keys 
                        if key in state_dict
                    }
                
                chunk.processed = True
                logger.debug(f"Streamed chunk {chunk.chunk_id} with {len(chunk.tensors)} tensors")
                
                return chunk
                
            except Exception as e:
                logger.error(f"Failed to stream chunk {chunk.chunk_id}: {e}")
                raise
    
    async def stream_model(self, chunks: List[ModelChunk]) -> AsyncGenerator[ModelChunk, None]:
        """Stream the entire model chunk by chunk."""
        self._streaming_active = True
        
        try:
            # Create prefetch tasks
            prefetch_tasks = []
            for i in range(min(self.config.prefetch_chunks, len(chunks))):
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
                
                # Prefetch next chunk if available
                next_chunk_idx = i + self.config.prefetch_chunks
                if next_chunk_idx < len(chunks):
                    prefetch_tasks.append(
                        asyncio.create_task(self.stream_chunk(chunks[next_chunk_idx]))
                    )
                
                yield chunk
                
                # Clean up old prefetch tasks
                if len(prefetch_tasks) > self.config.prefetch_chunks:
                    prefetch_tasks.pop(0)
        
        finally:
            self._streaming_active = False
    
    async def get_chunk_by_id(self, chunk_id: int, chunks: List[ModelChunk]) -> Optional[ModelChunk]:
        """Get a specific chunk by ID."""
        if chunk_id < len(chunks):
            return await self.stream_chunk(chunks[chunk_id])
        return None
    
    @asynccontextmanager
    async def memory_context(self, operation_name: str):
        """Memory context manager for tracking memory usage."""
        start_memory = self._get_memory_usage()
        
        try:
            yield
        finally:
            end_memory = self._get_memory_usage()
            memory_delta = end_memory - start_memory
            
            if memory_delta > 0:
                self._memory_usage += memory_delta
                logger.debug(f"{operation_name}: Memory usage +{memory_delta:.2f}MB")
            
            # Cleanup if memory usage is high
            if self._memory_usage > self.config.memory_limit_gb * 1024:
                await self._cleanup_memory()
    
    async def _cleanup_memory(self):
        """Clean up memory when usage is high."""
        logger.info("Performing memory cleanup...")
        
        # Clear processed chunks that are no longer needed
        chunks_to_remove = []
        for chunk_id, chunk in self._processed_chunks.items():
            if chunk.processed and chunk_id < self._current_chunk - 2:
                chunks_to_remove.append(chunk_id)
        
        for chunk_id in chunks_to_remove:
            del self._processed_chunks[chunk_id]
        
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
    
    async def save_chunk(self, chunk: ModelChunk, output_path: str):
        """Save a processed chunk to disk."""
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save as safetensors for efficiency
            if self.config.enable_compression:
                from safetensors.torch import save_file
                save_file(chunk.tensors, str(output_path))
            else:
                torch.save(chunk.tensors, str(output_path))
            
            logger.debug(f"Saved chunk {chunk.chunk_id} to {output_path}")
            
        except Exception as e:
            logger.error(f"Failed to save chunk {chunk.chunk_id}: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Get streaming statistics."""
        return {
            'total_chunks': self._total_chunks,
            'current_chunk': self._current_chunk,
            'streaming_active': self._streaming_active,
            'memory_usage_mb': self._memory_usage,
            'memory_limit_mb': self.config.memory_limit_gb * 1024,
            'processed_chunks': len(self._processed_chunks)
        }


# Example usage
async def example_usage():
    """Example of how to use the AsyncModelStreamer."""
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    
    # Create streamer
    config = StreamConfig(
        chunk_size_mb=50,
        max_concurrent_chunks=2,
        prefetch_chunks=1,
        memory_limit_gb=4.0
    )
    
    streamer = AsyncModelStreamer(model_path, config)
    
    try:
        # Load metadata
        print("Loading model metadata...")
        metadata = await streamer.load_model_metadata()
        print(f"Model has {metadata['total_tensors']} tensors, "
              f"{metadata['total_size_mb']:.2f}MB total")
        
        # Create chunks
        print("Creating chunks...")
        chunks = await streamer.create_chunks(metadata)
        print(f"Created {len(chunks)} chunks")
        
        # Stream model
        print("Streaming model...")
        async for chunk in streamer.stream_model(chunks):
            print(f"Processing chunk {chunk.chunk_id}: "
                  f"{len(chunk.tensors)} tensors, {chunk.size_mb:.2f}MB")
            
            # Process chunk here (pruning, quantization, etc.)
            # ...
            
            # Clean up chunk from memory
            chunk.tensors.clear()
        
        print("Streaming completed!")
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(example_usage())
