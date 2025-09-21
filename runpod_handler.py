#!/usr/bin/env python3
"""
DreamFast RunPod Serverless Handler
==================================

Specialized serverless handler for DreamFast SDXL pipeline with:
- Concurrent processing support
- ADetailer integration
- Waifu2x upscaling
- Optimized streaming pipeline
- Dynamic concurrency adjustment
- Progress updates and error handling
"""

import asyncio
import json
import logging
import time
import torch
import gc
import psutil
from typing import Dict, Any, Optional, List
from pathlib import Path
import base64
from io import BytesIO
from PIL import Image

# RunPod import with fallback for local development
# Note: RunPod SDK is only available in the Docker container environment
try:
    import runpod  # type: ignore[import-untyped]
    RUNPOD_AVAILABLE = True
except ImportError:
    RUNPOD_AVAILABLE = False
    # Create mock runpod module for local development and testing
    class MockRunPod:
        class serverless:
            @staticmethod
            def progress_update(job: Dict[str, Any], message: str) -> None:
                """Mock progress update for local testing"""
                print(f"[MOCK] Progress: {message}")
            
            @staticmethod
            def start(config: Dict[str, Any]) -> None:
                """Mock serverless start for local testing"""
                print("[MOCK] RunPod serverless start - would start with config:", config.keys())
    
    runpod = MockRunPod()  # type: ignore

# Import DreamFast components
try:
    from production_pipeline import ProductionDiffusionPipeline
    PRODUCTION_PIPELINE_AVAILABLE = True
except ImportError:
    PRODUCTION_PIPELINE_AVAILABLE = False
    ProductionDiffusionPipeline = None

try:
    from adetailer_processor import ADetailerProcessor
    ADETAILER_AVAILABLE = True
except ImportError:
    ADETAILER_AVAILABLE = False
    ADetailerProcessor = None

try:
    from modern_waifu2x_processor import ModernWaifu2xProcessor
    MODERN_WAI2X_AVAILABLE = True
except ImportError:
    MODERN_WAI2X_AVAILABLE = False
    ModernWaifu2xProcessor = None

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for pipeline management
pipeline = None
adetailer_processor = None
waifu2x_processor = None
request_count = 0
start_time = time.time()

# Concurrency metrics
current_requests = 0
max_concurrent_requests = 4  # Start conservative
request_history = []

def get_memory_usage():
    """Get current memory usage in MB"""
    process = psutil.Process()
    return process.memory_info().rss / 1024 / 1024

def get_gpu_memory_usage():
    """Get GPU memory usage if available"""
    if torch.cuda.is_available():
        return torch.cuda.memory_allocated() / 1024 / 1024
    return 0

def adjust_concurrency(current_concurrency):
    """
    Dynamic concurrency adjustment based on system metrics
    """
    global request_count, start_time
    
    # Calculate request rate (requests per minute)
    current_time = time.time()
    elapsed_minutes = (current_time - start_time) / 60.0
    request_rate = request_count / max(elapsed_minutes, 1.0)
    
    # Memory constraints
    memory_usage = get_memory_usage()
    gpu_memory = get_gpu_memory_usage()
    
    # Configuration parameters
    max_concurrency = 8  # Maximum concurrent requests
    min_concurrency = 1  # Minimum to maintain responsiveness
    high_request_rate_threshold = 10  # requests per minute
    memory_threshold_mb = 6000  # 6GB memory limit
    gpu_memory_threshold_mb = 8000  # 8GB GPU memory limit
    
    logger.info(f"Concurrency metrics - Rate: {request_rate:.2f}/min, Memory: {memory_usage:.1f}MB, GPU: {gpu_memory:.1f}MB")
    
    # Scale down if memory usage is too high
    if memory_usage > memory_threshold_mb or gpu_memory > gpu_memory_threshold_mb:
        if current_concurrency > min_concurrency:
            logger.warning(f"High memory usage detected, scaling down concurrency")
            return max(current_concurrency - 1, min_concurrency)
    
    # Scale up if request rate is high and memory allows
    elif (request_rate > high_request_rate_threshold and 
          current_concurrency < max_concurrency and
          memory_usage < memory_threshold_mb * 0.8):
        logger.info(f"High request rate detected, scaling up concurrency")
        return min(current_concurrency + 1, max_concurrency)
    
    # Scale down if request rate is low
    elif (request_rate < high_request_rate_threshold * 0.5 and 
          current_concurrency > min_concurrency):
        logger.info(f"Low request rate detected, scaling down concurrency")
        return max(current_concurrency - 1, min_concurrency)
    
    return current_concurrency

def load_model_registry():
    """Load the model registry created during Docker build"""
    try:
        with open('/app/model_registry.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.warning(f"Could not load model registry: {str(e)}")
        return {"noobaixl": [], "sd15": [], "lora": []}

async def initialize_pipeline():
    """Initialize the DreamFast pipeline and processors"""
    global pipeline, adetailer_processor, waifu2x_processor
    
    logger.info("Initializing DreamFast pipeline...")
    
    # Load and log model registry
    model_registry = load_model_registry()
    logger.info(f"Available models - NOOBAIXL: {len(model_registry['noobaixl'])}, SD1.5: {len(model_registry['sd15'])}, LoRA: {len(model_registry['lora'])}")
    
    if model_registry['noobaixl']:
        logger.info("NOOBAIXL models:")
        for model in model_registry['noobaixl']:
            size_mb = model['size'] / (1024*1024)
            logger.info(f"  - {model['name']}: {size_mb:.1f} MB")
    
    try:
        # Initialize production pipeline
        if PRODUCTION_PIPELINE_AVAILABLE:
            pipeline = ProductionDiffusionPipeline()
            logger.info("Production pipeline initialized")
        else:
            logger.error("Production pipeline not available")
            return False
        
        # Initialize ADetailer processor
        if ADETAILER_AVAILABLE:
            adetailer_processor = ADetailerProcessor()
            logger.info("ADetailer processor initialized")
        else:
            logger.warning("ADetailer processor not available")
        
        # Initialize Waifu2x processor
        if MODERN_WAI2X_AVAILABLE:
            waifu2x_processor = ModernWaifu2xProcessor()
            logger.info("Modern Waifu2x processor initialized")
        else:
            logger.warning("Modern Waifu2x processor not available")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize pipeline: {str(e)}")
        return False

def image_to_base64(image: Image.Image) -> str:
    """Convert PIL Image to base64 string"""
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return img_str

def base64_to_image(base64_str: str) -> Image.Image:
    """Convert base64 string to PIL Image"""
    img_data = base64.b64decode(base64_str)
    return Image.open(BytesIO(img_data))

async def process_request(job: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main request processing function with concurrent support
    """
    global request_count, current_requests
    
    request_count += 1
    current_requests += 1
    job_id = job.get("id", "unknown")
    
    try:
        logger.info(f"Processing job {job_id}, concurrent requests: {current_requests}")
        
        # Extract input parameters
        job_input = job["input"]
        
        # Required parameters
        prompt = job_input.get("prompt", "")
        if not prompt:
            return {"error": "Prompt is required"}
        
        # Optional parameters with defaults
        negative_prompt = job_input.get("negative_prompt", "")
        width = job_input.get("width", 1024)
        height = job_input.get("height", 1024)
        num_inference_steps = job_input.get("num_inference_steps", 20)
        guidance_scale = job_input.get("guidance_scale", 7.5)
        seed = job_input.get("seed", None)
        
        # Processing options
        use_adetailer = job_input.get("use_adetailer", False)
        use_upscaling = job_input.get("use_upscaling", False)
        upscale_factor = job_input.get("upscale_factor", 2)
        
        # Model selection
        model_type = job_input.get("model_type", "sdxl")  # sdxl or sd15
        model_path = job_input.get("model_path", None)
        
        # Validate model path if provided
        if model_path:
            model_registry = load_model_registry()
            valid_models = []
            for category in model_registry.values():
                valid_models.extend([model['path'] for model in category])
            
            if model_path not in valid_models:
                logger.warning(f"Requested model not found in registry: {model_path}")
                # Don't fail, let the pipeline handle it
        
        # Log model selection
        if model_path:
            logger.info(f"Using custom model: {model_path}")
        else:
            logger.info(f"Using default {model_type} model")
        
        # Progress update
        runpod.serverless.progress_update(job, "Initializing generation...")
        
        # Prepare generation parameters for production pipeline
        generation_params = {
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "width": width,
            "height": height,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
            "seed": seed,
        }
        
        # Map model selection to production pipeline format
        if model_path:
            # Extract model name from path for production pipeline
            model_name = Path(model_path).stem
            generation_params["model_name"] = model_name
        
        # Map processing options to production pipeline parameters
        generation_params.update({
            "enable_adetailer": use_adetailer,
            "enable_waifu2x": use_upscaling,
            "waifu2x_scale": float(upscale_factor),
            "waifu2x_method": "noise_scale",
            "waifu2x_noise_level": 1,
            "waifu2x_style": "art"
        })
        
        # Generate image using production pipeline (handles ADetailer and Waifu2x internally)
        runpod.serverless.progress_update(job, "Generating image...")
        
        if pipeline:
            result = await pipeline.generate_image(**generation_params)
            
            if "error" in result:
                return {"error": result["error"]}
            
            image = result.get("image")
            if not image:
                return {"error": "Failed to generate image"}
            
            # Log processing status from production pipeline
            processing_info = result.get("processing_info", {})
            if processing_info.get("adetailer_applied"):
                logger.info("ADetailer processing completed by production pipeline")
            if processing_info.get("waifu2x_applied"):
                logger.info(f"Waifu2x upscaling completed by production pipeline")
                
        else:
            return {"error": "Pipeline not initialized"}
        
        # Convert image to base64 for response
        runpod.serverless.progress_update(job, "Finalizing output...")
        
        image_base64 = image_to_base64(image)
        
        # Memory cleanup
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        gc.collect()
        
        # Prepare response
        processing_info = result.get("processing_info", {})
        response = {
            "image": image_base64,
            "prompt": prompt,
            "negative_prompt": negative_prompt,
            "width": width,
            "height": height,
            "num_inference_steps": num_inference_steps,
            "guidance_scale": guidance_scale,
            "seed": result.get("seed", seed),
            "model_name": generation_params.get("model_name", "default"),
            "processing": {
                "adetailer_used": processing_info.get("adetailer_applied", use_adetailer),
                "upscaling_used": processing_info.get("waifu2x_applied", use_upscaling),
                "upscale_factor": upscale_factor if use_upscaling else 1,
                "generation_time": result.get("generation_time", 0),
                "total_time": result.get("total_time", 0)
            },
            "system_info": {
                "memory_usage_mb": get_memory_usage(),
                "gpu_memory_mb": get_gpu_memory_usage(),
                "concurrent_requests": current_requests
            }
        }
        
        logger.info(f"Job {job_id} completed successfully")
        return response
        
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {str(e)}")
        return {
            "error": f"Processing failed: {str(e)}",
            "job_id": job_id
        }
    
    finally:
        current_requests -= 1

async def handler(job: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main handler function for RunPod serverless
    """
    try:
        # Initialize pipeline on first request
        if pipeline is None:
            initialization_success = await initialize_pipeline()
            if not initialization_success:
                return {"error": "Failed to initialize DreamFast pipeline"}
        
        # Process the request
        result = await process_request(job)
        
        return result
        
    except Exception as e:
        logger.error(f"Handler error: {str(e)}")
        return {"error": f"Handler failed: {str(e)}"}

# Synchronous wrapper for the async handler
def sync_handler(job: Dict[str, Any]) -> Dict[str, Any]:
    """Synchronous wrapper for the async handler"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(handler(job))

if __name__ == "__main__":
    logger.info("Starting DreamFast RunPod serverless worker...")
    logger.info(f"RunPod SDK: {'Available' if RUNPOD_AVAILABLE else 'Mock (Local Development)'}")
    logger.info(f"Production Pipeline: {'Available' if PRODUCTION_PIPELINE_AVAILABLE else 'Not Available'}")
    logger.info(f"ADetailer: {'Available' if ADETAILER_AVAILABLE else 'Not Available'}")
    logger.info(f"Modern Waifu2x: {'Available' if MODERN_WAI2X_AVAILABLE else 'Not Available'}")
    logger.info(f"CUDA Available: {torch.cuda.is_available()}")
    
    if RUNPOD_AVAILABLE:
        # Start the serverless worker with concurrent support
        runpod.serverless.start({
            "handler": sync_handler,
            "concurrency_modifier": adjust_concurrency,
            "return_aggregate_stream": True
        })
    else:
        logger.warning("RunPod SDK not available - running in local development mode")
        logger.info("To test with RunPod, install: pip install runpod")
        
        # For local testing, you could add a simple test here
        test_job = {
            "id": "test_local",
            "input": {
                "prompt": "A beautiful landscape with mountains and a lake",
                "width": 512,
                "height": 512,
                "num_inference_steps": 10
            }
        }
        
        logger.info("Running local test...")
        try:
            result = sync_handler(test_job)
            logger.info(f"Local test completed: {type(result)}")
        except Exception as e:
            logger.error(f"Local test failed: {str(e)}")
