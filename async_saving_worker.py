#!/usr/bin/env python3
"""
Async Saving Worker for SDXL Models
===================================

This module provides an async worker for saving processed SDXL model chunks
with various output formats and compression options.
"""

import asyncio
import torch
import time
import gc
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import logging
import json

from async_worker_coordinator import AsyncWorker, Task, TaskResult, WorkerConfig, WorkerType

logger = logging.getLogger(__name__)


@dataclass
class SavingConfig:
    """Configuration for saving operations."""
    output_format: str = "safetensors"  # Output format: safetensors, torch, h5
    compression_level: int = 6  # Compression level (1-9)
    enable_compression: bool = True  # Enable compression
    save_metadata: bool = True  # Save metadata
    save_intermediate: bool = False  # Save intermediate results
    chunk_size_mb: int = 100  # Chunk size for large files
    max_file_size_mb: int = 1000  # Maximum file size before splitting
    enable_checksums: bool = True  # Enable checksums for integrity


@dataclass
class SavingResult:
    """Result of a saving operation."""
    chunk_id: int
    output_path: str
    file_size_mb: float
    compression_ratio: float
    processing_time: float
    checksum: Optional[str] = None
    metadata_saved: bool = False


class AsyncSavingWorker(AsyncWorker):
    """Async worker for saving SDXL model chunks."""
    
    def __init__(self, worker_id: str, config: WorkerConfig):
        super().__init__(worker_id, config)
        self.saving_config = SavingConfig()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Saving statistics
        self._total_chunks_saved = 0
        self._total_file_size_mb = 0.0
        self._total_saving_time = 0.0
        self._saved_files = []
        
        logger.info(f"AsyncSavingWorker {worker_id} initialized on device: {self.device}")
    
    def set_saving_config(self, config: SavingConfig):
        """Set the saving configuration."""
        self.saving_config = config
        logger.info(f"Updated saving config: format={config.output_format}, "
                   f"compression={config.enable_compression}")
    
    async def _execute_task(self, task: Task) -> TaskResult:
        """Execute a saving task."""
        start_time = time.time()
        
        try:
            # Extract task data
            chunk_data = task.data
            chunk_id = chunk_data.get('chunk_id', 0)
            tensors = chunk_data.get('tensors', {})
            output_path = chunk_data.get('output_path', f"chunk_{chunk_id}.safetensors")
            metadata = chunk_data.get('metadata', {})
            
            if not tensors:
                raise ValueError("No tensors provided for saving")
            
            logger.debug(f"Saving chunk {chunk_id} with {len(tensors)} tensors to {output_path}")
            
            # Save tensors
            result = await self._save_tensors(tensors, output_path, metadata, chunk_id)
            
            # Update global statistics
            self._total_chunks_saved += 1
            self._total_file_size_mb += result.file_size_mb
            self._total_saving_time += result.processing_time
            self._saved_files.append(result.output_path)
            
            processing_time = time.time() - start_time
            
            logger.info(f"Saved chunk {chunk_id}: {result.file_size_mb:.2f}MB "
                       f"(compression: {result.compression_ratio:.2f}x) in {processing_time:.2f}s")
            
            return TaskResult(
                task_id=task.task_id,
                success=True,
                result=result,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"Saving task {task.task_id} failed: {e}")
            
            return TaskResult(
                task_id=task.task_id,
                success=False,
                error=e,
                processing_time=processing_time,
                worker_id=self.worker_id
            )
    
    async def _save_tensors(self, tensors: Dict[str, torch.Tensor], output_path: str, 
                          metadata: Dict[str, Any], chunk_id: int) -> SavingResult:
        """Save tensors to file."""
        # Run saving in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            self._save_tensors_sync, 
            tensors, 
            output_path, 
            metadata, 
            chunk_id
        )
    
    def _save_tensors_sync(self, tensors: Dict[str, torch.Tensor], output_path: str, 
                          metadata: Dict[str, Any], chunk_id: int) -> SavingResult:
        """Synchronous tensor saving implementation."""
        start_time = time.time()
        
        try:
            # Ensure output directory exists
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Calculate original size
            original_size = sum(
                tensor.numel() * tensor.element_size() 
                for tensor in tensors.values() 
                if isinstance(tensor, torch.Tensor)
            )
            
            # Save based on format
            if self.saving_config.output_format == "safetensors":
                file_size = self._save_safetensors(tensors, output_path, metadata)
            elif self.saving_config.output_format == "torch":
                file_size = self._save_torch(tensors, output_path, metadata)
            elif self.saving_config.output_format == "torch_compressed":
                file_size = self._save_torch_compressed(tensors, output_path, metadata)
            elif self.saving_config.output_format == "h5":
                file_size = self._save_h5(tensors, output_path, metadata)
            else:
                raise ValueError(f"Unsupported output format: {self.saving_config.output_format}")
            
            # Calculate compression ratio
            compression_ratio = original_size / (file_size * 1024 * 1024) if file_size > 0 else 1.0
            
            # Calculate checksum if enabled
            checksum = None
            if self.saving_config.enable_checksums:
                checksum = self._calculate_checksum(output_path)
            
            processing_time = time.time() - start_time
            
            return SavingResult(
                chunk_id=chunk_id,
                output_path=str(output_path),
                file_size_mb=file_size,
                compression_ratio=compression_ratio,
                processing_time=processing_time,
                checksum=checksum,
                metadata_saved=bool(metadata)
            )
            
        except Exception as e:
            logger.error(f"Saving failed for chunk {chunk_id}: {e}")
            raise
    
    def _save_safetensors(self, tensors: Dict[str, torch.Tensor], output_path: Path, 
                         metadata: Dict[str, Any]) -> float:
        """Save tensors in SafeTensors format with optimization for quantized tensors."""
        try:
            from safetensors.torch import save_file
            
            # Optimize tensors for saving
            optimized_tensors = {}
            total_original_size = 0
            total_optimized_size = 0
            
            for key, tensor in tensors.items():
                if isinstance(tensor, torch.Tensor):
                    original_size = tensor.numel() * tensor.element_size()
                    total_original_size += original_size
                    
                    # Check if tensor is sparse enough to benefit from sparse storage
                    zeros = (tensor == 0).sum().item()
                    sparsity = zeros / tensor.numel()
                    
                    if sparsity > 0.8:  # More than 80% zeros - use sparse storage
                        # Convert to sparse format for highly sparse tensors
                        sparse_tensor = tensor.to_sparse()
                        optimized_tensors[key] = sparse_tensor
                        # Estimate sparse storage size (indices + values)
                        sparse_size = sparse_tensor.indices().numel() * 4 + sparse_tensor.values().numel() * tensor.element_size()
                        total_optimized_size += sparse_size
                        logger.debug(f"Using sparse storage for {key} (sparsity: {sparsity:.1%})")
                    elif tensor.dtype == torch.uint8:
                        # INT8 quantized - keep as is
                        optimized_tensors[key] = tensor
                        total_optimized_size += tensor.numel() * 1  # 1 byte per element
                    elif tensor.dtype == torch.float16:
                        # FP16 - keep as is
                        optimized_tensors[key] = tensor
                        total_optimized_size += tensor.numel() * 2  # 2 bytes per element
                    else:
                        # Other types - keep as is
                        optimized_tensors[key] = tensor
                        total_optimized_size += original_size
                else:
                    optimized_tensors[key] = tensor
            
            # Prepare metadata
            if self.saving_config.save_metadata and metadata:
                # Add metadata to tensors (SafeTensors supports metadata)
                for key, value in metadata.items():
                    if key not in optimized_tensors:
                        optimized_tensors[f"__metadata__.{key}"] = torch.tensor([value])
            
            # Save tensors
            save_file(optimized_tensors, str(output_path))
            
            # Get file size
            file_size = output_path.stat().st_size / (1024 * 1024)
            
            # Log compression info
            if total_original_size > 0:
                compression_ratio = total_original_size / (file_size * 1024 * 1024)
                logger.debug(f"SafeTensors compression: {compression_ratio:.2f}x "
                           f"({total_original_size / (1024*1024):.1f}MB -> {file_size:.1f}MB)")
            
            return file_size
            
        except ImportError:
            logger.warning("SafeTensors not available, falling back to torch format")
            return self._save_torch(tensors, output_path, metadata)
    
    def _save_torch(self, tensors: Dict[str, torch.Tensor], output_path: Path, 
                   metadata: Dict[str, Any]) -> float:
        """Save tensors in PyTorch format."""
        try:
            # Prepare data for saving
            save_data = {
                'tensors': tensors,
                'metadata': metadata if self.saving_config.save_metadata else {}
            }
            
            # Save with compression if enabled
            if self.saving_config.enable_compression:
                torch.save(save_data, str(output_path), _use_new_zipfile_serialization=True)
            else:
                torch.save(save_data, str(output_path))
            
            # Get file size
            file_size = output_path.stat().st_size / (1024 * 1024)
            
            return file_size
            
        except Exception as e:
            logger.error(f"Torch saving failed: {e}")
            raise
    
    def _save_torch_compressed(self, tensors: Dict[str, torch.Tensor], output_path: Path, 
                              metadata: Dict[str, Any]) -> float:
        """Save tensors in PyTorch format with aggressive compression for sparse tensors."""
        try:
            # Optimize tensors for compression
            optimized_tensors = {}
            total_original_size = 0
            
            for key, tensor in tensors.items():
                if isinstance(tensor, torch.Tensor):
                    original_size = tensor.numel() * tensor.element_size()
                    total_original_size += original_size
                    
                    # Check if tensor is sparse enough to benefit from sparse storage
                    zeros = (tensor == 0).sum().item()
                    sparsity = zeros / tensor.numel()
                    
                    if sparsity > 0.5:  # More than 50% zeros - use sparse storage
                        # Convert to sparse format for sparse tensors
                        sparse_tensor = tensor.to_sparse()
                        optimized_tensors[key] = sparse_tensor
                        logger.debug(f"Using sparse storage for {key} (sparsity: {sparsity:.1%})")
                    else:
                        # Keep dense tensors as is
                        optimized_tensors[key] = tensor
                else:
                    optimized_tensors[key] = tensor
            
            # Prepare data for saving
            save_data = {
                'tensors': optimized_tensors,
                'metadata': metadata if self.saving_config.save_metadata else {}
            }
            
            # Save with maximum compression
            torch.save(save_data, str(output_path), _use_new_zipfile_serialization=True)
            
            # Get file size
            file_size = output_path.stat().st_size / (1024 * 1024)
            
            # Log compression info
            if total_original_size > 0:
                compression_ratio = total_original_size / (file_size * 1024 * 1024)
                logger.debug(f"Torch compressed: {compression_ratio:.2f}x "
                           f"({total_original_size / (1024*1024):.1f}MB -> {file_size:.1f}MB)")
            
            return file_size
            
        except Exception as e:
            logger.error(f"Torch compressed saving failed: {e}")
            raise
    
    def _save_h5(self, tensors: Dict[str, torch.Tensor], output_path: Path, 
                metadata: Dict[str, Any]) -> float:
        """Save tensors in HDF5 format."""
        try:
            import h5py
            
            with h5py.File(str(output_path), 'w') as f:
                # Save tensors
                for key, tensor in tensors.items():
                    if isinstance(tensor, torch.Tensor):
                        # Convert to numpy and save
                        f.create_dataset(key, data=tensor.cpu().numpy())
                
                # Save metadata
                if self.saving_config.save_metadata and metadata:
                    metadata_group = f.create_group('metadata')
                    for key, value in metadata.items():
                        if isinstance(value, (str, int, float)):
                            metadata_group.attrs[key] = value
            
            # Get file size
            file_size = output_path.stat().st_size / (1024 * 1024)
            
            return file_size
            
        except ImportError:
            logger.warning("HDF5 not available, falling back to torch format")
            return self._save_torch(tensors, output_path, metadata)
        except Exception as e:
            logger.error(f"HDF5 saving failed: {e}")
            raise
    
    def _calculate_checksum(self, file_path: Path) -> str:
        """Calculate checksum for file integrity."""
        try:
            import hashlib
            
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            
            return hash_md5.hexdigest()
            
        except Exception as e:
            logger.warning(f"Checksum calculation failed: {e}")
            return None
    
    async def save_final_model(self, all_tensors: Dict[str, torch.Tensor], 
                             output_path: str, metadata: Dict[str, Any]) -> SavingResult:
        """Save the final assembled model."""
        task = Task(
            task_id="save_final_model",
            worker_type=WorkerType.SAVING,
            data={
                'chunk_id': -1,  # Special ID for final model
                'tensors': all_tensors,
                'output_path': output_path,
                'metadata': metadata
            }
        )
        
        # Submit task and wait for result
        task_id = await self.submit_task(task)
        
        # Wait for completion (simplified - in real implementation, you'd track futures)
        await asyncio.sleep(0.1)  # Placeholder
        
        return SavingResult(
            chunk_id=-1,
            output_path=output_path,
            file_size_mb=0.0,  # Placeholder
            compression_ratio=1.0,  # Placeholder
            processing_time=0.0,  # Placeholder
            metadata_saved=True
        )
    
    def get_saving_stats(self) -> Dict[str, Any]:
        """Get saving-specific statistics."""
        return {
            'total_chunks_saved': self._total_chunks_saved,
            'total_file_size_mb': self._total_file_size_mb,
            'total_saving_time': self._total_saving_time,
            'avg_saving_time': self._total_saving_time / max(self._total_chunks_saved, 1),
            'avg_file_size_mb': self._total_file_size_mb / max(self._total_chunks_saved, 1),
            'saved_files': self._saved_files,
            'saving_config': {
                'output_format': self.saving_config.output_format,
                'compression_level': self.saving_config.compression_level,
                'enable_compression': self.saving_config.enable_compression,
                'save_metadata': self.saving_config.save_metadata,
                'enable_checksums': self.saving_config.enable_checksums
            }
        }
    
    async def cleanup_memory(self):
        """Clean up memory after saving operations."""
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.debug(f"Memory cleanup completed for worker {self.worker_id}")


# Example usage
async def example_usage():
    """Example of how to use the AsyncSavingWorker."""
    
    # Create worker config
    config = WorkerConfig(
        worker_type=WorkerType.SAVING,
        max_concurrent_tasks=1,
        timeout_seconds=600.0
    )
    
    # Create saving worker
    worker = AsyncSavingWorker("saving_worker_1", config)
    
    # Set saving configuration
    saving_config = SavingConfig(
        output_format="safetensors",
        compression_level=6,
        enable_compression=True,
        save_metadata=True,
        enable_checksums=True
    )
    worker.set_saving_config(saving_config)
    
    try:
        # Start worker
        await worker.start()
        
        # Create example task
        example_tensors = {
            'layer1.weight': torch.randn(1000, 1000),
            'layer1.bias': torch.randn(1000),
            'attention.weight': torch.randn(512, 512),
            'embedding.weight': torch.randn(10000, 512)
        }
        
        example_metadata = {
            'chunk_id': 0,
            'component_type': 'diffusion_model',
            'processing_time': 1.5,
            'sparsity': 0.15
        }
        
        task = Task(
            task_id="save_example",
            worker_type=WorkerType.SAVING,
            data={
                'chunk_id': 0,
                'tensors': example_tensors,
                'output_path': './output/chunk_0.safetensors',
                'metadata': example_metadata
            }
        )
        
        # Submit task
        await worker.submit_task(task)
        
        # Wait a bit for processing
        await asyncio.sleep(2)
        
        # Get stats
        stats = worker.get_saving_stats()
        print(f"Saving stats: {stats}")
        
    finally:
        # Clean shutdown
        await worker.stop()


if __name__ == "__main__":
    asyncio.run(example_usage())
