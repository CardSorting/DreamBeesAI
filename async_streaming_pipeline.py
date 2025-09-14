#!/usr/bin/env python3
"""
Async Streaming Pipeline for SDXL Model Processing
=================================================

This module provides the main streaming pipeline that coordinates all workers
to process SDXL models for pruning and quantization operations.
"""

import asyncio
import time
import logging
import torch
from typing import Dict, List, Optional, Any, AsyncGenerator, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import json

from async_model_streamer import AsyncModelStreamer, StreamConfig, ModelChunk
from async_worker_coordinator import (
    AsyncWorkerCoordinator, WorkerConfig, WorkerType, Task, TaskResult
)
from async_pruning_worker import AsyncPruningWorker, PruningConfig
from async_quantization_worker import AsyncQuantizationWorker, QuantizationConfig

logger = logging.getLogger(__name__)


@dataclass
class PipelineConfig:
    """Configuration for the streaming pipeline."""
    # Model streaming
    chunk_size_mb: int = 100
    max_concurrent_chunks: int = 4
    prefetch_chunks: int = 2
    memory_limit_gb: float = 8.0
    
    # Worker configuration
    num_pruning_workers: int = 2
    num_quantization_workers: int = 1
    num_validation_workers: int = 1
    num_saving_workers: int = 1
    
    # Processing configuration
    enable_pruning: bool = True
    enable_quantization: bool = True
    enable_validation: bool = True
    enable_saving: bool = True
    
    # Pruning configuration
    pruning_sparsity: float = 0.15
    pruning_method: str = "magnitude"
    preserve_attention: bool = True
    preserve_embeddings: bool = True
    
    # Quantization configuration
    quantization_method: str = "int8"
    per_channel_quantization: bool = True
    symmetric_quantization: bool = True
    
    # Output configuration
    output_dir: str = "./output"
    save_intermediate: bool = False
    save_final_model: bool = True
    
    # Performance configuration
    max_processing_time: float = 3600.0  # 1 hour
    progress_report_interval: float = 30.0  # 30 seconds


@dataclass
class ProcessingStats:
    """Statistics for the processing pipeline."""
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    total_chunks: int = 0
    processed_chunks: int = 0
    failed_chunks: int = 0
    total_parameters: int = 0
    parameters_pruned: int = 0
    parameters_quantized: int = 0
    memory_saved_mb: float = 0.0
    compression_ratio: float = 0.0
    processing_stages: Dict[str, float] = field(default_factory=dict)


class AsyncStreamingPipeline:
    """Main streaming pipeline for SDXL model processing."""
    
    def __init__(self, model_path: str, config: Optional[PipelineConfig] = None):
        self.model_path = Path(model_path)
        self.config = config or PipelineConfig()
        
        # Initialize components
        self.streamer = None
        self.coordinator = None
        self.stats = ProcessingStats()
        self._running = False
        self._shutdown_event = asyncio.Event()
        
        # Processing queues
        self._chunk_queue = asyncio.Queue(maxsize=self.config.max_concurrent_chunks)
        self._processed_chunks = {}
        self._failed_chunks = {}
        
        # Progress tracking
        self._last_progress_report = time.time()
        
        logger.info(f"AsyncStreamingPipeline initialized for {model_path}")
    
    async def initialize(self):
        """Initialize the pipeline components."""
        logger.info("Initializing streaming pipeline...")
        
        # Initialize model streamer
        stream_config = StreamConfig(
            chunk_size_mb=self.config.chunk_size_mb,
            max_concurrent_chunks=self.config.max_concurrent_chunks,
            prefetch_chunks=self.config.prefetch_chunks,
            memory_limit_gb=self.config.memory_limit_gb
        )
        self.streamer = AsyncModelStreamer(str(self.model_path), stream_config)
        
        # Initialize worker coordinator
        self.coordinator = AsyncWorkerCoordinator()
        
        # Register worker configurations
        await self._register_worker_configs()
        
        # Create workers
        await self._create_workers()
        
        logger.info("Pipeline initialization completed")
    
    async def initialize_with_configs(self, worker_configs: Dict, pruning_config: PruningConfig):
        """Initialize the pipeline with custom worker and pruning configurations."""
        logger.info("Initializing streaming pipeline with custom configurations...")
        
        # Initialize model streamer
        stream_config = StreamConfig(
            chunk_size_mb=self.config.chunk_size_mb,
            max_concurrent_chunks=self.config.max_concurrent_chunks,
            prefetch_chunks=self.config.prefetch_chunks,
            memory_limit_gb=self.config.memory_limit_gb
        )
        self.streamer = AsyncModelStreamer(str(self.model_path), stream_config)
        
        # Initialize worker coordinator
        self.coordinator = AsyncWorkerCoordinator()
        
        # Register custom worker configurations
        for worker_type, config in worker_configs.items():
            self.coordinator.register_worker_config(config)
        
        # Create workers with custom configurations
        await self._create_workers_with_configs(worker_configs, pruning_config)
        
        logger.info("Pipeline initialization with custom configurations completed")
    
    async def _register_worker_configs(self):
        """Register worker configurations."""
        # Pruning workers
        if self.config.enable_pruning:
            pruning_config = WorkerConfig(
                worker_type=WorkerType.PRUNING,
                max_concurrent_tasks=2,
                timeout_seconds=300.0,
                priority=1
            )
            self.coordinator.register_worker_config(pruning_config)
        
        # Quantization workers
        if self.config.enable_quantization:
            quantization_config = WorkerConfig(
                worker_type=WorkerType.QUANTIZATION,
                max_concurrent_tasks=1,
                timeout_seconds=300.0,
                priority=2
            )
            self.coordinator.register_worker_config(quantization_config)
        
        # Validation workers
        if self.config.enable_validation:
            validation_config = WorkerConfig(
                worker_type=WorkerType.VALIDATION,
                max_concurrent_tasks=1,
                timeout_seconds=180.0,
                priority=3
            )
            self.coordinator.register_worker_config(validation_config)
        
        # Saving workers
        if self.config.enable_saving:
            saving_config = WorkerConfig(
                worker_type=WorkerType.SAVING,
                max_concurrent_tasks=1,
                timeout_seconds=600.0,
                priority=4
            )
            self.coordinator.register_worker_config(saving_config)
    
    async def _create_workers(self):
        """Create and configure workers."""
        # Create pruning workers
        if self.config.enable_pruning:
            for i in range(self.config.num_pruning_workers):
                worker_id = await self.coordinator.create_worker(WorkerType.PRUNING)
                worker = self.coordinator.workers[worker_id]
                
                # Configure pruning worker
                if isinstance(worker, AsyncPruningWorker):
                    pruning_config = PruningConfig(
                        sparsity=self.config.pruning_sparsity,
                        method=self.config.pruning_method,
                        preserve_attention=self.config.preserve_attention,
                        preserve_embeddings=self.config.preserve_embeddings
                    )
                    worker.set_pruning_config(pruning_config)
        
        # Create quantization workers
        if self.config.enable_quantization:
            for i in range(self.config.num_quantization_workers):
                worker_id = await self.coordinator.create_worker(WorkerType.QUANTIZATION)
                worker = self.coordinator.workers[worker_id]
                
                # Configure quantization worker
                if isinstance(worker, AsyncQuantizationWorker):
                    quantization_config = QuantizationConfig(
                        method=self.config.quantization_method,
                        per_channel=self.config.per_channel_quantization,
                        symmetric=self.config.symmetric_quantization,
                        preserve_attention=self.config.preserve_attention,
                        preserve_embeddings=self.config.preserve_embeddings
                    )
                    worker.set_quantization_config(quantization_config)
        
        # Create validation workers
        if self.config.enable_validation:
            for i in range(self.config.num_validation_workers):
                await self.coordinator.create_worker(WorkerType.VALIDATION)
        
        # Create saving workers
        if self.config.enable_saving:
            for i in range(self.config.num_saving_workers):
                await self.coordinator.create_worker(WorkerType.SAVING)
    
    async def _create_workers_with_configs(self, worker_configs: Dict, pruning_config: PruningConfig):
        """Create workers with custom configurations."""
        # Create workers based on custom configurations
        for worker_type, config in worker_configs.items():
            if not config.enabled:
                continue
                
            # Create multiple workers based on max_concurrent_tasks
            for i in range(config.max_concurrent_tasks):
                worker_id = await self.coordinator.create_worker(worker_type)
                worker = self.coordinator.workers[worker_id]
                
                # Configure specific worker types
                if worker_type == WorkerType.PRUNING and isinstance(worker, AsyncPruningWorker):
                    worker.set_pruning_config(pruning_config)
                elif worker_type == WorkerType.QUANTIZATION and isinstance(worker, AsyncQuantizationWorker):
                    # Use default quantization config for now
                    quantization_config = QuantizationConfig(
                        method="int8",
                        per_channel=True,
                        symmetric=True,
                        preserve_attention=True,
                        preserve_embeddings=True
                    )
                    worker.set_quantization_config(quantization_config)
    
    async def process_model(self) -> ProcessingStats:
        """Process the entire model through the pipeline."""
        logger.info("Starting model processing pipeline...")
        
        self._running = True
        self.stats.start_time = time.time()
        
        try:
            # Initialize pipeline
            await self.initialize()
            
            # Start all workers
            await self.coordinator.start_all_workers()
            
            # Load model metadata and create chunks
            logger.info("Loading model metadata...")
            metadata = await self.streamer.load_model_metadata()
            chunks = await self.streamer.create_chunks(metadata)
            
            self.stats.total_chunks = len(chunks)
            self.stats.total_parameters = sum(
                sum(metadata['tensor_info'][key]['size_mb'] * 1024 * 1024 / 4 
                    for key in chunk.tensor_keys 
                    if key in metadata['tensor_info'])
                for chunk in chunks
            )
            
            logger.info(f"Model has {metadata['total_tensors']} tensors, "
                       f"{metadata['total_size_mb']:.2f}MB total, "
                       f"{len(chunks)} chunks")
            
            # Process chunks through the pipeline
            logger.debug(f"Starting to process {len(chunks)} chunks")
            await self._process_chunks_pipeline(chunks)
            logger.debug("Finished processing all chunks")
            
            # Finalize processing
            await self._finalize_processing()
            
            self.stats.end_time = time.time()
            logger.info("Model processing completed successfully!")
            
            return self.stats
            
        except Exception as e:
            logger.error(f"Model processing failed: {e}")
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            self.stats.end_time = time.time()
            raise
        
        finally:
            # Cleanup
            await self._cleanup()
    
    async def _process_chunks_pipeline(self, chunks: List[ModelChunk]):
        """Process chunks through the entire pipeline."""
        # Create processing tasks
        processing_tasks = []
        
        for chunk in chunks:
            # Stream chunk
            streamed_chunk = await self.streamer.stream_chunk(chunk)
            
            # Create processing pipeline for this chunk
            task = asyncio.create_task(self._process_single_chunk(streamed_chunk))
            processing_tasks.append(task)
        
        # Wait for all chunks to be processed
        results = await asyncio.gather(*processing_tasks, return_exceptions=True)
        
        # Process results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Chunk {i} processing failed: {result}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                self.stats.failed_chunks += 1
            else:
                logger.debug(f"Chunk {i} processed successfully: {result}")
                self.stats.processed_chunks += 1
    
    async def _process_single_chunk(self, chunk: ModelChunk) -> Dict[str, Any]:
        """Process a single chunk through the pipeline."""
        chunk_id = chunk.chunk_id
        logger.debug(f"Processing chunk {chunk_id}")
        
        try:
            # Determine component type
            component_type = self._determine_component_type(chunk)
            logger.debug(f"Chunk {chunk_id} component type: {component_type}")
            
            # Stage 1: Pruning (if enabled)
            if self.config.enable_pruning:
                logger.debug(f"Applying pruning to chunk {chunk_id}")
                pruned_result = await self._apply_pruning(chunk, component_type)
                if pruned_result:
                    logger.debug(f"Pruning result: {pruned_result}")
                    self.stats.parameters_pruned += pruned_result.parameters_pruned
                    self.stats.memory_saved_mb += pruned_result.memory_saved_mb
                else:
                    logger.debug(f"No pruning result for chunk {chunk_id}")
            
            # Stage 2: Quantization (if enabled)
            if self.config.enable_quantization:
                logger.debug(f"Applying quantization to chunk {chunk_id}")
                quantized_result = await self._apply_quantization(chunk, component_type)
                if quantized_result:
                    logger.debug(f"Quantization result: {quantized_result}")
                    self.stats.parameters_quantized += quantized_result.total_parameters
                    self.stats.compression_ratio += quantized_result.compression_ratio
                else:
                    logger.debug(f"No quantization result for chunk {chunk_id}")
            
            # Stage 3: Validation (if enabled)
            if self.config.enable_validation:
                logger.debug(f"Applying validation to chunk {chunk_id}")
                validation_result = await self._apply_validation(chunk)
                if not validation_result:
                    raise ValueError(f"Validation failed for chunk {chunk_id}")
            
            # Store processed chunk for final model assembly
            self._processed_chunks[chunk_id] = chunk
            logger.debug(f"Stored chunk {chunk_id} in processed chunks")
            
            # Stage 4: Saving (if enabled)
            if self.config.enable_saving:
                logger.debug(f"Saving chunk {chunk_id}")
                await self._save_chunk(chunk)
            
            # Report progress
            await self._report_progress()
            
            return {
                'chunk_id': chunk_id,
                'success': True,
                'component_type': component_type
            }
            
        except Exception as e:
            logger.error(f"Chunk {chunk_id} processing failed: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            self._failed_chunks[chunk_id] = str(e)
            raise
    
    async def _apply_pruning(self, chunk: ModelChunk, component_type: str) -> Optional[Any]:
        """Apply pruning to a chunk."""
        try:
            # Get a pruning worker
            pruning_workers = self.coordinator.get_worker_by_type(WorkerType.PRUNING)
            if not pruning_workers:
                logger.warning("No pruning workers available")
                return None
            
            worker_id = pruning_workers[0]
            worker = self.coordinator.workers[worker_id]
            
            if isinstance(worker, AsyncPruningWorker):
                # Apply pruning directly - this modifies tensors in-place
                result = await worker._prune_component_tensors(
                    chunk.tensors, component_type, chunk.chunk_id
                )
                
                # Log tensor modification verification
                if result and result.parameters_pruned > 0:
                    # Verify that tensors were actually modified
                    total_zeros = sum(
                        (tensor == 0).sum().item() 
                        for tensor in chunk.tensors.values() 
                        if isinstance(tensor, torch.Tensor)
                    )
                    logger.debug(f"Chunk {chunk.chunk_id} after pruning: {total_zeros:,} zero elements")
                
                return result
            else:
                logger.warning("Worker is not a pruning worker")
                return None
                
        except Exception as e:
            logger.error(f"Pruning failed for chunk {chunk.chunk_id}: {e}")
            return None
    
    async def _apply_quantization(self, chunk: ModelChunk, component_type: str) -> Optional[Any]:
        """Apply quantization to a chunk."""
        try:
            # Get a quantization worker
            quant_workers = self.coordinator.get_worker_by_type(WorkerType.QUANTIZATION)
            if not quant_workers:
                logger.warning("No quantization workers available")
                return None
            
            worker_id = quant_workers[0]
            worker = self.coordinator.workers[worker_id]
            
            if isinstance(worker, AsyncQuantizationWorker):
                # Count zeros before quantization to verify pruning was preserved
                zeros_before = sum(
                    (tensor == 0).sum().item() 
                    for tensor in chunk.tensors.values() 
                    if isinstance(tensor, torch.Tensor)
                )
                
                # Apply quantization directly - this should preserve pruned zeros
                result = await worker._quantize_component_tensors(
                    chunk.tensors, component_type, chunk.chunk_id
                )
                
                # Verify that pruning was preserved after quantization
                zeros_after = sum(
                    (tensor == 0).sum().item() 
                    for tensor in chunk.tensors.values() 
                    if isinstance(tensor, torch.Tensor)
                )
                
                if zeros_before > 0:
                    preservation_ratio = zeros_after / zeros_before if zeros_before > 0 else 1.0
                    logger.debug(f"Chunk {chunk.chunk_id} quantization: {zeros_before:,} -> {zeros_after:,} zeros "
                               f"(preservation: {preservation_ratio:.2%})")
                    
                    if preservation_ratio < 0.8:  # Less than 80% preservation
                        logger.warning(f"Chunk {chunk.chunk_id}: Quantization may have overwritten pruned values!")
                
                return result
            else:
                logger.warning("Worker is not a quantization worker")
                return None
                
        except Exception as e:
            logger.error(f"Quantization failed for chunk {chunk.chunk_id}: {e}")
            return None
    
    async def _apply_validation(self, chunk: ModelChunk) -> bool:
        """Apply validation to a chunk."""
        # Placeholder validation logic
        return True
    
    async def _save_chunk(self, chunk: ModelChunk):
        """Save a processed chunk."""
        if self.config.save_intermediate:
            output_path = Path(self.config.output_dir) / f"chunk_{chunk.chunk_id}.safetensors"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                from safetensors.torch import save_file
                save_file(chunk.tensors, str(output_path))
                logger.debug(f"Saved intermediate chunk {chunk.chunk_id} to {output_path}")
            except Exception as e:
                logger.error(f"Failed to save chunk {chunk.chunk_id}: {e}")
                raise
    
    def _determine_component_type(self, chunk: ModelChunk) -> str:
        """Determine the SDXL component type for a chunk."""
        # Analyze tensor keys to determine component type
        for key in chunk.tensor_keys:
            if any(comp in key for comp in ['conditioner', 'text_encoder']):
                return 'conditioner'
            elif any(comp in key for comp in ['diffusion_model', 'transformer']):
                return 'diffusion_model'
            elif any(comp in key for comp in ['vae', 'first_stage_model']):
                return 'vae'
        
        return 'unknown'
    
    async def _report_progress(self):
        """Report processing progress."""
        current_time = time.time()
        if current_time - self._last_progress_report >= self.config.progress_report_interval:
            progress = (self.stats.processed_chunks + self.stats.failed_chunks) / self.stats.total_chunks * 100
            
            logger.info(f"Progress: {progress:.1f}% "
                       f"({self.stats.processed_chunks + self.stats.failed_chunks}/{self.stats.total_chunks} chunks)")
            
            # Log worker statistics
            system_stats = self.coordinator.get_system_stats()
            logger.info(f"Workers: {system_stats['running_workers']}/{system_stats['total_workers']} active, "
                       f"{system_stats['total_tasks_completed']} tasks completed")
            
            self._last_progress_report = current_time
    
    async def _finalize_processing(self):
        """Finalize the processing pipeline."""
        logger.info("Finalizing processing...")
        
        # Calculate final statistics
        if self.stats.total_parameters > 0:
            self.stats.compression_ratio = self.stats.total_parameters / (
                self.stats.total_parameters - self.stats.parameters_pruned
            )
        
        # Save final model if requested
        if self.config.save_final_model:
            await self._save_final_model()
        
        # Generate processing report
        try:
            await self._generate_report()
        except Exception as e:
            logger.warning(f"Failed to generate report: {e}")
            # Continue without report
    
    async def _save_final_model(self):
        """Save the final processed model."""
        logger.info("Saving final model...")
        
        # Collect all processed chunks
        final_tensors = {}
        total_chunks = len(self._processed_chunks)
        
        logger.info(f"Assembling final model from {total_chunks} processed chunks...")
        
        for chunk_id, chunk in self._processed_chunks.items():
            if chunk.tensors:
                # Verify tensors have been processed (contain zeros from pruning)
                total_zeros = sum(
                    (tensor == 0).sum().item() 
                    for tensor in chunk.tensors.values() 
                    if isinstance(tensor, torch.Tensor)
                )
                final_tensors.update(chunk.tensors)
                logger.debug(f"Added chunk {chunk_id} with {len(chunk.tensors)} tensors, {total_zeros:,} zeros")
        
        if not final_tensors:
            logger.warning("No processed tensors found to save")
            return
        
        # Save as compressed torch format for better compression
        output_path = Path(self.config.output_dir) / "processed_model.pt"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # Use torch.save with compression for better size reduction
            save_data = {
                'tensors': final_tensors,
                'metadata': {
                    'total_tensors': len(final_tensors),
                    'processing_stats': {
                        'total_chunks_processed': total_chunks,
                        'parameters_pruned': self.stats.parameters_pruned,
                        'parameters_quantized': self.stats.parameters_quantized,
                        'memory_saved_mb': self.stats.memory_saved_mb,
                        'compression_ratio': self.stats.compression_ratio
                    }
                }
            }
            torch.save(save_data, str(output_path), _use_new_zipfile_serialization=True)
            
            # Get file size
            file_size_mb = output_path.stat().st_size / (1024 * 1024)
            
            # Verify the final model contains pruned tensors
            total_zeros_in_final = sum(
                (tensor == 0).sum().item() 
                for tensor in final_tensors.values() 
                if isinstance(tensor, torch.Tensor)
            )
            
            logger.info(f"✅ Final model saved to: {output_path}")
            logger.info(f"📊 Model contains {len(final_tensors)} tensors")
            logger.info(f"📁 File size: {file_size_mb:.2f}MB")
            logger.info(f"🔍 Total zero elements in final model: {total_zeros_in_final:,}")
            
            if total_zeros_in_final == 0:
                logger.error("❌ CRITICAL: Final model contains NO zeros - pruning was not preserved!")
            elif total_zeros_in_final < 1000:  # Arbitrary threshold
                logger.warning(f"⚠️  Final model has very few zeros ({total_zeros_in_final:,}) - pruning may not be effective")
            else:
                logger.info(f"✅ Pruning preserved: {total_zeros_in_final:,} zero elements in final model")
            
            # Also save a metadata file
            metadata_path = output_path.parent / "model_metadata.json"
            metadata = {
                'total_tensors': len(final_tensors),
                'file_size_mb': file_size_mb,
                'processing_stats': {
                    'total_chunks_processed': total_chunks,
                    'parameters_pruned': self.stats.parameters_pruned,
                    'parameters_quantized': self.stats.parameters_quantized,
                    'memory_saved_mb': self.stats.memory_saved_mb,
                    'compression_ratio': self.stats.compression_ratio
                },
                'tensor_info': {
                    key: {
                        'shape': list(tensor.shape),
                        'dtype': str(tensor.dtype),
                        'size_mb': tensor.numel() * tensor.element_size() / (1024 * 1024)
                    }
                    for key, tensor in final_tensors.items()
                    if hasattr(tensor, 'shape') and hasattr(tensor, 'dtype')
                }
            }
            
            import json
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"📄 Metadata saved to: {metadata_path}")
            
        except Exception as e:
            logger.error(f"Failed to save final model: {e}")
            raise
    
    async def _generate_report(self):
        """Generate a processing report."""
        report = {
            'processing_stats': {
                'start_time': self.stats.start_time,
                'end_time': self.stats.end_time,
                'total_time': self.stats.end_time - self.stats.start_time if self.stats.end_time else 0,
                'total_chunks': self.stats.total_chunks,
                'processed_chunks': self.stats.processed_chunks,
                'failed_chunks': self.stats.failed_chunks,
                'success_rate': self.stats.processed_chunks / max(self.stats.total_chunks, 1),
                'total_parameters': self.stats.total_parameters,
                'parameters_pruned': self.stats.parameters_pruned,
                'parameters_quantized': self.stats.parameters_quantized,
                'memory_saved_mb': self.stats.memory_saved_mb,
                'compression_ratio': self.stats.compression_ratio
            },
            'configuration': {
                'chunk_size_mb': self.config.chunk_size_mb,
                'pruning_sparsity': self.config.pruning_sparsity,
                'quantization_method': self.config.quantization_method,
                'num_workers': {
                    'pruning': self.config.num_pruning_workers,
                    'quantization': self.config.num_quantization_workers,
                    'validation': self.config.num_validation_workers,
                    'saving': self.config.num_saving_workers
                }
            },
            'worker_stats': self.coordinator.get_system_stats() if self.coordinator else {}
        }
        
        # Save report
        report_path = Path(self.config.output_dir) / "processing_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Processing report saved to: {report_path}")
    
    async def _cleanup(self):
        """Clean up resources."""
        logger.info("Cleaning up pipeline resources...")
        
        if self.coordinator:
            await self.coordinator.stop_all_workers()
        
        self._running = False
        self._shutdown_event.set()
    
    def get_stats(self) -> ProcessingStats:
        """Get current processing statistics."""
        return self.stats
    
    def is_running(self) -> bool:
        """Check if the pipeline is running."""
        return self._running


# Example usage
async def example_usage():
    """Example of how to use the AsyncStreamingPipeline."""
    model_path = "/Users/bozoegg/Desktop/qwen_pruner_new/model/model.safetensors"
    
    # Create pipeline configuration
    config = PipelineConfig(
        chunk_size_mb=50,
        max_concurrent_chunks=2,
        num_pruning_workers=2,
        num_quantization_workers=1,
        pruning_sparsity=0.15,
        quantization_method="int8",
        output_dir="./output"
    )
    
    # Create pipeline
    pipeline = AsyncStreamingPipeline(model_path, config)
    
    try:
        # Process model
        stats = await pipeline.process_model()
        
        print(f"Processing completed!")
        print(f"Total time: {stats.end_time - stats.start_time:.2f}s")
        print(f"Chunks processed: {stats.processed_chunks}/{stats.total_chunks}")
        print(f"Memory saved: {stats.memory_saved_mb:.2f}MB")
        print(f"Compression ratio: {stats.compression_ratio:.2f}x")
        
    except Exception as e:
        print(f"Processing failed: {e}")


if __name__ == "__main__":
    asyncio.run(example_usage())
