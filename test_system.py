#!/usr/bin/env python3
"""
Test Script for Async Streaming System
=====================================

Simple test script to verify the async streaming system components work correctly.
"""

import asyncio
import torch
import tempfile
import shutil
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_model_streamer():
    """Test the AsyncModelStreamer component."""
    logger.info("Testing AsyncModelStreamer...")
    
    # Create a dummy model file for testing
    dummy_tensors = {
        'layer1.weight': torch.randn(100, 100),
        'layer1.bias': torch.randn(100),
        'layer2.weight': torch.randn(50, 100),
        'layer2.bias': torch.randn(50),
        'embedding.weight': torch.randn(1000, 100)
    }
    
    with tempfile.NamedTemporaryFile(suffix='.safetensors', delete=False) as tmp_file:
        from safetensors.torch import save_file
        save_file(dummy_tensors, tmp_file.name)
        model_path = tmp_file.name
    
    try:
        from async_model_streamer import AsyncModelStreamer, StreamConfig
        
        # Create streamer
        config = StreamConfig(chunk_size_mb=1, max_concurrent_chunks=2)
        streamer = AsyncModelStreamer(model_path, config)
        
        # Test metadata loading
        metadata = await streamer.load_model_metadata()
        assert 'total_tensors' in metadata
        assert 'total_size_mb' in metadata
        logger.info(f"✓ Metadata loaded: {metadata['total_tensors']} tensors")
        
        # Test chunk creation
        chunks = await streamer.create_chunks(metadata)
        assert len(chunks) > 0
        logger.info(f"✓ Created {len(chunks)} chunks")
        
        # Test chunk streaming
        for i, chunk in enumerate(chunks[:2]):  # Test first 2 chunks
            streamed_chunk = await streamer.stream_chunk(chunk)
            assert len(streamed_chunk.tensors) > 0
            logger.info(f"✓ Streamed chunk {i}: {len(streamed_chunk.tensors)} tensors")
        
        logger.info("✓ AsyncModelStreamer test passed!")
        
    finally:
        # Cleanup
        Path(model_path).unlink(missing_ok=True)


async def test_worker_coordinator():
    """Test the AsyncWorkerCoordinator component."""
    logger.info("Testing AsyncWorkerCoordinator...")
    
    try:
        from async_worker_coordinator import AsyncWorkerCoordinator, WorkerConfig, WorkerType
        
        # Create coordinator
        coordinator = AsyncWorkerCoordinator()
        
        # Register worker config
        config = WorkerConfig(
            worker_type=WorkerType.PRUNING,
            max_concurrent_tasks=1,
            timeout_seconds=10.0
        )
        coordinator.register_worker_config(config)
        
        # Create worker
        worker_id = await coordinator.create_worker(WorkerType.PRUNING)
        assert worker_id in coordinator.workers
        logger.info(f"✓ Created worker: {worker_id}")
        
        # Start worker
        await coordinator.start_worker(worker_id)
        assert coordinator.workers[worker_id]._running
        logger.info("✓ Worker started")
        
        # Get stats
        stats = coordinator.get_system_stats()
        assert stats['total_workers'] == 1
        logger.info("✓ System stats retrieved")
        
        # Stop worker
        await coordinator.stop_worker(worker_id)
        logger.info("✓ Worker stopped")
        
        logger.info("✓ AsyncWorkerCoordinator test passed!")
        
    except Exception as e:
        logger.error(f"AsyncWorkerCoordinator test failed: {e}")
        raise


async def test_pruning_worker():
    """Test the AsyncPruningWorker component."""
    logger.info("Testing AsyncPruningWorker...")
    
    try:
        from async_worker_coordinator import WorkerConfig, WorkerType
        from async_pruning_worker import AsyncPruningWorker, PruningConfig
        
        # Create worker
        config = WorkerConfig(
            worker_type=WorkerType.PRUNING,
            max_concurrent_tasks=1,
            timeout_seconds=10.0
        )
        worker = AsyncPruningWorker("test_pruning_worker", config)
        
        # Configure worker
        pruning_config = PruningConfig(
            sparsity=0.1,
            method="magnitude",
            preserve_attention=True
        )
        worker.set_pruning_config(pruning_config)
        
        # Start worker
        await worker.start()
        assert worker._running
        logger.info("✓ Pruning worker started")
        
        # Test pruning functionality
        test_tensor = torch.randn(100, 100)
        original_norm = test_tensor.norm().item()
        
        # Prune tensor
        pruned_count = worker._prune_tensor_sync(test_tensor, 0.1, "test_tensor")
        assert pruned_count > 0
        logger.info(f"✓ Pruned {pruned_count} parameters")
        
        # Check that tensor was modified
        new_norm = test_tensor.norm().item()
        assert new_norm < original_norm
        logger.info("✓ Tensor was successfully pruned")
        
        # Stop worker
        await worker.stop()
        logger.info("✓ Pruning worker stopped")
        
        logger.info("✓ AsyncPruningWorker test passed!")
        
    except Exception as e:
        logger.error(f"AsyncPruningWorker test failed: {e}")
        raise


async def test_quantization_worker():
    """Test the AsyncQuantizationWorker component."""
    logger.info("Testing AsyncQuantizationWorker...")
    
    try:
        from async_worker_coordinator import WorkerConfig, WorkerType
        from async_quantization_worker import AsyncQuantizationWorker, QuantizationConfig
        
        # Create worker
        config = WorkerConfig(
            worker_type=WorkerType.QUANTIZATION,
            max_concurrent_tasks=1,
            timeout_seconds=10.0
        )
        worker = AsyncQuantizationWorker("test_quantization_worker", config)
        
        # Configure worker
        quantization_config = QuantizationConfig(
            method="int8",
            per_channel=True,
            symmetric=True
        )
        worker.set_quantization_config(quantization_config)
        
        # Start worker
        await worker.start()
        assert worker._running
        logger.info("✓ Quantization worker started")
        
        # Test quantization functionality
        test_tensor = torch.randn(100, 100)
        original_dtype = test_tensor.dtype
        
        # Quantize tensor
        quantized_tensor, compression_ratio, error = worker._quantize_tensor_sync(
            test_tensor, "int8", "test_tensor"
        )
        assert compression_ratio > 1.0
        assert error >= 0.0
        logger.info(f"✓ Quantized tensor: {compression_ratio:.2f}x compression")
        
        # Stop worker
        await worker.stop()
        logger.info("✓ Quantization worker stopped")
        
        logger.info("✓ AsyncQuantizationWorker test passed!")
        
    except Exception as e:
        logger.error(f"AsyncQuantizationWorker test failed: {e}")
        raise


async def test_integration():
    """Test integration between components."""
    logger.info("Testing component integration...")
    
    try:
        from async_worker_coordinator import AsyncWorkerCoordinator, WorkerConfig, WorkerType, Task
        from async_pruning_worker import AsyncPruningWorker, PruningConfig
        
        # Create coordinator with pruning worker
        coordinator = AsyncWorkerCoordinator()
        coordinator.register_worker_config(WorkerConfig(
            worker_type=WorkerType.PRUNING,
            max_concurrent_tasks=1,
            timeout_seconds=10.0
        ))
        
        # Create and configure worker
        worker_id = await coordinator.create_worker(WorkerType.PRUNING)
        worker = coordinator.workers[worker_id]
        
        if isinstance(worker, AsyncPruningWorker):
            pruning_config = PruningConfig(sparsity=0.1, method="magnitude")
            worker.set_pruning_config(pruning_config)
        
        # Start coordinator
        await coordinator.start_all_workers()
        logger.info("✓ Coordinator started with workers")
        
        # Create test task
        test_tensors = {
            'layer1.weight': torch.randn(50, 50),
            'layer1.bias': torch.randn(50)
        }
        
        task = Task(
            task_id="integration_test",
            worker_type=WorkerType.PRUNING,
            data={
                'chunk_id': 0,
                'tensors': test_tensors,
                'component_type': 'test'
            }
        )
        
        # Submit task
        task_id = await coordinator.submit_task(task)
        assert task_id == "integration_test"
        logger.info("✓ Task submitted successfully")
        
        # Wait for processing
        await asyncio.sleep(1)
        
        # Check stats
        stats = coordinator.get_system_stats()
        logger.info(f"✓ Integration test stats: {stats}")
        
        # Stop coordinator
        await coordinator.stop_all_workers()
        logger.info("✓ Coordinator stopped")
        
        logger.info("✓ Integration test passed!")
        
    except Exception as e:
        logger.error(f"Integration test failed: {e}")
        raise


async def main():
    """Run all tests."""
    logger.info("Starting async streaming system tests...")
    
    try:
        await test_model_streamer()
        await test_worker_coordinator()
        await test_pruning_worker()
        await test_quantization_worker()
        await test_integration()
        
        logger.info("🎉 All tests passed successfully!")
        return 0
        
    except Exception as e:
        logger.error(f"❌ Tests failed: {e}")
        return 1


if __name__ == "__main__":
    import sys
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
