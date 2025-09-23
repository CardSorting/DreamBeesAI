#!/usr/bin/env python3
"""
FastAPI Backend for DreamFast Diffusion Pipeline
===============================================

A comprehensive FastAPI backend that provides REST API endpoints for:
- Image generation with Stable Diffusion models
- Model management (list, switch, load)
- System monitoring and health checks
- Streaming support for real-time generation

Features:
- Async/await support for high performance
- Multiple model architecture support (SD1.5, SDXL, V-pred)
- Hot model switching without restart
- Real-time generation progress
- Comprehensive error handling
- Automatic model discovery
- Memory optimization
"""

import asyncio
import base64
import io
import json
import logging
import time
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
import uuid

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, status
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, Field, validator
from PIL import Image
import uvicorn

# Import our production pipeline
from production_pipeline import ProductionDiffusionPipeline, list_available_models

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI app initialization
app = FastAPI(
    title="DreamFast Diffusion API",
    description="High-performance Stable Diffusion API with model switching and image enhancement",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Global pipeline instance
pipeline_instance: Optional[ProductionDiffusionPipeline] = None

# Pydantic models for request/response validation
class ImageGenerationRequest(BaseModel):
    """Request model for image generation."""
    prompt: str = Field(..., description="Text prompt for image generation", min_length=1, max_length=1000)
    negative_prompt: Optional[str] = Field(None, description="Negative prompt", max_length=1000)
    width: int = Field(512, description="Image width", ge=64, le=2048)
    height: int = Field(512, description="Image height", ge=64, le=2048)
    num_inference_steps: int = Field(20, description="Number of inference steps", ge=1, le=100)
    guidance_scale: float = Field(7.0, description="CFG guidance scale", ge=1.0, le=20.0)
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")
    scheduler: str = Field("DPM++ 2M", description="Sampling scheduler")
    model_name: Optional[str] = Field(None, description="Model name to use")
    lora_scale: Optional[float] = Field(None, description="LoRA scale for SDXL models", ge=-3.0, le=3.0)
    return_image: bool = Field(True, description="Return base64 encoded image")
    return_metadata: bool = Field(True, description="Return generation metadata")

    @validator('width', 'height')
    def validate_dimensions(cls, v):
        """Ensure dimensions are multiples of 8."""
        if v % 8 != 0:
            # Round down to nearest multiple of 8
            v = (v // 8) * 8
        return v

class ModelSwitchRequest(BaseModel):
    """Request model for switching models."""
    model_name: str = Field(..., description="Name of the model to switch to")


class ImageGenerationResponse(BaseModel):
    """Response model for image generation."""
    success: bool
    image_data: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class ModelInfo(BaseModel):
    """Model information model."""
    name: str
    path: str
    size_gb: float
    architecture: str
    is_fallback: bool
    recommended_resolutions: List[Dict[str, Any]]
    recommended_cfg: Dict[str, float]
    recommended_steps: Dict[str, int]
    recommended_samplers: List[str]

class SystemStatus(BaseModel):
    """System status model."""
    status: str
    pipeline_loaded: bool
    current_model: Optional[str]
    memory_usage_mb: float
    available_models: int
    device: str
    uptime_seconds: float

# Global variables for tracking
startup_time = time.time()

# Dependency to get pipeline instance
async def get_pipeline() -> ProductionDiffusionPipeline:
    """Get or create pipeline instance."""
    global pipeline_instance
    if pipeline_instance is None:
        pipeline_instance = ProductionDiffusionPipeline()
        logger.info("🚀 Created new pipeline instance")
    return pipeline_instance

# Utility functions
def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
    """Convert PIL Image to base64 string."""
    buffer = io.BytesIO()
    image.save(buffer, format=format)
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return img_str

def base64_to_image(base64_str: str) -> Image.Image:
    """Convert base64 string to PIL Image."""
    img_data = base64.b64decode(base64_str)
    return Image.open(io.BytesIO(img_data))

# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "DreamFast Diffusion API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "status": "operational"
    }

@app.get("/health", response_model=SystemStatus)
async def health_check():
    """Health check endpoint."""
    pipeline = await get_pipeline()
    
    try:
        memory_usage = pipeline.get_memory_usage()
        current_model = pipeline.current_model_path.stem if pipeline.current_model_path else None
        available_models = len(pipeline.get_available_models())
        
        return SystemStatus(
            status="healthy",
            pipeline_loaded=pipeline.is_loaded,
            current_model=current_model,
            memory_usage_mb=memory_usage,
            available_models=available_models,
            device=pipeline.device,
            uptime_seconds=time.time() - startup_time
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return SystemStatus(
            status="unhealthy",
            pipeline_loaded=False,
            current_model=None,
            memory_usage_mb=0.0,
            available_models=0,
            device="unknown",
            uptime_seconds=time.time() - startup_time
        )

@app.get("/models", response_model=Dict[str, Any])
async def list_models():
    """List all available models."""
    try:
        models_info = list_available_models()
        return {
            "success": True,
            "models": models_info["available_models"],
            "model_count": models_info["model_count"],
            "architectures": models_info["architectures"]
        }
    except Exception as e:
        logger.error(f"Failed to list models: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list models: {str(e)}")

@app.get("/models/{model_name}", response_model=ModelInfo)
async def get_model_info(model_name: str):
    """Get detailed information about a specific model."""
    try:
        models_info = list_available_models()
        models = models_info["available_models"]
        
        if model_name not in models:
            raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found")
        
        model_data = models[model_name]
        return ModelInfo(**model_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get model info for {model_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get model info: {str(e)}")

@app.post("/models/switch", response_model=Dict[str, Any])
async def switch_model(request: ModelSwitchRequest, pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)):
    """Switch to a different model."""
    try:
        result = pipeline.switch_model(request.model_name)
        logger.info(f"Model switched to: {request.model_name}")
        return {
            "success": True,
            "message": f"Model switched to {request.model_name}",
            "result": result
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to switch model: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to switch model: {str(e)}")

@app.post("/models/load", response_model=Dict[str, Any])
async def load_model(
    model_name: Optional[str] = None,
    pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)
):
    """Load a model (optionally switch first)."""
    try:
        result = await pipeline.load_model(model_name)
        logger.info(f"Model loaded: {model_name or 'default'}")
        return {
            "success": True,
            "message": "Model loaded successfully",
            "result": result
        }
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load model: {str(e)}")

@app.post("/generate", response_model=ImageGenerationResponse)
async def generate_image(
    request: ImageGenerationRequest,
    background_tasks: BackgroundTasks,
    pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)
):
    """Generate an image using the diffusion pipeline."""
    try:
        logger.info(f"Starting image generation with prompt: {request.prompt[:50]}...")
        
        # Generate image
        result = await pipeline.generate_image(
            prompt=request.prompt,
            negative_prompt=request.negative_prompt,
            width=request.width,
            height=request.height,
            num_inference_steps=request.num_inference_steps,
            guidance_scale=request.guidance_scale,
            seed=request.seed,
            scheduler=request.scheduler,
            model_name=request.model_name,
            lora_scale=request.lora_scale,
        )
        
        # Prepare response
        response_data = {"success": True}
        
        if request.return_image:
            response_data["image_data"] = image_to_base64(result["image"])
        
        if request.return_metadata:
            response_data["metadata"] = {
                "inference_time": result["inference_time"],
                "total_time": result["total_time"],
                "memory_usage_mb": result["memory_usage_mb"],
                "peak_memory_mb": result["peak_memory_mb"],
                "seed_used": result["seed_used"],
                "actual_dimensions": result["actual_dimensions"],
                "parameters": result["parameters"]
            }
        
        logger.info(f"Image generation completed in {result['total_time']:.3f}s")
        return ImageGenerationResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Image generation failed: {e}")
        return ImageGenerationResponse(
            success=False,
            error=str(e)
        )

@app.post("/generate/stream")
async def generate_image_stream(
    request: ImageGenerationRequest,
    pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)
):
    """Generate image with streaming progress updates."""
    async def generate_with_progress():
        try:
            # Send initial status
            yield f"data: {json.dumps({'status': 'starting', 'message': 'Initializing generation...'})}\n\n"
            
            # Generate image
            result = await pipeline.generate_image(
                prompt=request.prompt,
                negative_prompt=request.negative_prompt,
                width=request.width,
                height=request.height,
                num_inference_steps=request.num_inference_steps,
                guidance_scale=request.guidance_scale,
                seed=request.seed,
                scheduler=request.scheduler,
                model_name=request.model_name,
                lora_scale=request.lora_scale,
            )
            
            # Send progress updates
            yield f"data: {json.dumps({'status': 'inference_complete', 'message': 'Inference completed'})}\n\n"
            
            # Send final result
            final_response = {
                "status": "complete",
                "success": True,
                "image_data": image_to_base64(result["image"]) if request.return_image else None,
                "metadata": {
                    "inference_time": result["inference_time"],
                    "total_time": result["total_time"],
                    "memory_usage_mb": result["memory_usage_mb"],
                    "peak_memory_mb": result["peak_memory_mb"],
                    "seed_used": result["seed_used"],
                    "actual_dimensions": result["actual_dimensions"],
                    "parameters": result["parameters"]
                } if request.return_metadata else None
            }
            
            yield f"data: {json.dumps(final_response)}\n\n"
            
        except Exception as e:
            logger.error(f"Streaming generation failed: {e}")
            yield f"data: {json.dumps({'status': 'error', 'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_with_progress(),
        media_type="text/plain",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )


@app.get("/status", response_model=Dict[str, Any])
async def get_status(pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)):
    """Get detailed system status."""
    try:
        memory_usage = pipeline.get_memory_usage()
        current_model = pipeline.current_model_path.stem if pipeline.current_model_path else None
        available_models = pipeline.get_available_models()
        fallback_model = pipeline.get_fallback_model()
        
        return {
            "success": True,
            "pipeline_loaded": pipeline.is_loaded,
            "current_model": current_model,
            "fallback_model": fallback_model,
            "available_models": available_models,
            "memory_usage_mb": memory_usage,
            "device": pipeline.device,
            "lora_loaded": pipeline.lora_loaded if hasattr(pipeline, 'lora_loaded') else False,
            "uptime_seconds": time.time() - startup_time,
            "stats": pipeline.stats
        }
    except Exception as e:
        logger.error(f"Failed to get status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")

@app.post("/cleanup")
async def cleanup_resources(pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)):
    """Clean up pipeline resources."""
    try:
        pipeline.cleanup()
        return {"success": True, "message": "Resources cleaned up successfully"}
    except Exception as e:
        logger.error(f"Cleanup failed: {e}")
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "error": exc.detail, "status_code": exc.status_code}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error", "detail": str(exc)}
    )

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize the pipeline on startup."""
    logger.info("🚀 Starting DreamFast Diffusion API")
    pipeline = await get_pipeline()
    
    # Load fallback model if available
    fallback_model = pipeline.get_fallback_model()
    if fallback_model:
        try:
            await pipeline.load_model(fallback_model)
            logger.info(f"✅ Loaded fallback model: {fallback_model}")
        except Exception as e:
            logger.warning(f"⚠️  Failed to load fallback model: {e}")
    
    logger.info("✅ API startup completed")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    logger.info("🛑 Shutting down DreamFast Diffusion API")
    global pipeline_instance
    if pipeline_instance:
        pipeline_instance.cleanup()
        pipeline_instance = None
    logger.info("✅ API shutdown completed")

# Main entry point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="DreamFast Diffusion FastAPI Backend")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    parser.add_argument("--workers", type=int, default=1, help="Number of worker processes")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development")
    
    args = parser.parse_args()
    
    logger.info(f"🚀 Starting FastAPI server on {args.host}:{args.port}")
    
    uvicorn.run(
        "fastapi_backend:app",
        host=args.host,
        port=args.port,
        workers=args.workers,
        reload=args.reload,
        log_level="info"
    )
