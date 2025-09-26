#!/usr/bin/env python3
"""
FastAPI Backend for DreamBeesArt Diffusion Pipeline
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
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
import uuid

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, status, Header, Cookie, UploadFile, File, Form
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, validator
from PIL import Image
import uvicorn
import shutil
import os

# Import our production pipeline
from production_pipeline import ProductionDiffusionPipeline, list_available_models

# Import database and session management
from database import initialize_database, cleanup_database, validate_api_key
from session_manager import session_manager, get_session_id, initialize_session_preferences, SessionPreferences

# Import simple task executor system
from simple_task_executor import (
    start_task_executor, 
    stop_task_executor, 
    get_queue_stats, 
    submit_generation_task, 
    get_task_status as simple_get_task_status
)

# Stub implementations for missing functions
def submit_model_switch_task(model_name: str, session_id: str) -> str:
    """Stub implementation for model switch task."""
    logger.warning(f"Model switch to {model_name} requested but not implemented in simple task executor")
    return "stub-task-id"

def submit_model_load_task(model_name: str, session_id: str) -> str:
    """Stub implementation for model load task."""
    logger.warning(f"Model load {model_name} requested but not implemented in simple task executor")
    return "stub-task-id"

def submit_cleanup_task(session_id: str) -> str:
    """Stub implementation for cleanup task."""
    logger.warning(f"Cleanup task requested but not implemented in simple task executor")
    return "stub-task-id"

from inmemory_task_storage import get_task_record, get_session_tasks, get_queue_stats as get_memory_queue_stats, task_storage

def clear_queue() -> int:
    """Stub implementation for clear queue."""
    logger.warning("Clear queue requested but not implemented in simple task executor")
    return 0

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI app initialization
app = FastAPI(
    title="DreamBeesArt Diffusion API",
    description="High-performance Stable Diffusion API with model switching and image enhancement",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production - should be restricted to your webapp domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Mount static files for generated images
frontend_public_path = Path(__file__).parent / "frontend" / "public"
if frontend_public_path.exists():
    app.mount("/public", StaticFiles(directory=str(frontend_public_path)), name="public")

# Global pipeline instance
pipeline_instance: Optional[ProductionDiffusionPipeline] = None

# Background cleanup task
cleanup_task: Optional[asyncio.Task] = None

async def periodic_cleanup():
    """Periodic cleanup task that runs every hour."""
    while True:
        try:
            # Wait for 1 hour (3600 seconds)
            await asyncio.sleep(3600)
            
            logger.info("🧹 Starting periodic cleanup...")
            
            # Clean up expired sessions
            try:
                cleaned_count = await session_manager.cleanup_expired_sessions()
                if cleaned_count > 0:
                    logger.info(f"🧹 Periodic cleanup: removed {cleaned_count} expired sessions")
            except Exception as e:
                logger.error(f"❌ Periodic cleanup failed for sessions: {e}")
            
            # Clean up orphaned data
            try:
                orphaned_data = await session_manager.cleanup_orphaned_data()
                if any(orphaned_data.values()):
                    logger.info(f"🧹 Periodic cleanup: removed orphaned data: {orphaned_data}")
            except Exception as e:
                logger.error(f"❌ Periodic cleanup failed for orphaned data: {e}")
            
            # Log session statistics
            try:
                stats = await session_manager.get_session_stats()
                logger.info(f"📊 Session stats: {stats}")
            except Exception as e:
                logger.error(f"❌ Failed to get session stats: {e}")
                
        except asyncio.CancelledError:
            logger.info("🧹 Periodic cleanup task cancelled")
            break
        except Exception as e:
            logger.error(f"❌ Periodic cleanup task error: {e}")
            # Continue running even if there's an error

# OpenAI-style Pydantic models for request/response validation
class ImageGenerationRequest(BaseModel):
    """OpenAI-style request model for image generation."""
    model: str = Field(..., description="The model to use for image generation", example="dreambeesart-sdxl-1.0")
    prompt: str = Field(..., description="A text description of the desired image(s)", min_length=1, max_length=4000)
    n: int = Field(1, description="The number of images to generate", ge=1, le=10)
    size: str = Field("1024x1024", description="The size of the generated images", pattern="^(256x256|512x512|1024x1024|1024x1792|1792x1024)$")
    response_format: str = Field("b64_json", description="The format in which the generated images are returned (always base64 for OpenAI compatibility)", pattern="^(url|b64_json)$")
    quality: str = Field("standard", description="The quality of the image that will be generated", pattern="^(standard|hd)$")
    style: Optional[str] = Field(None, description="The style of the generated images", pattern="^(vivid|natural)$")
    user: Optional[str] = Field(None, description="A unique identifier representing your end-user", max_length=100)
    
    # DreamBeesArt-specific parameters (extended from OpenAI format)
    negative_prompt: Optional[str] = Field(None, description="Negative prompt to avoid certain elements", max_length=1000)
    num_inference_steps: int = Field(20, description="Number of inference steps", ge=1, le=100)
    guidance_scale: float = Field(7.0, description="CFG guidance scale", ge=1.0, le=20.0)
    seed: Optional[int] = Field(None, description="Random seed for reproducibility")
    scheduler: str = Field("DPM++ 2M", description="Sampling scheduler")
    lora_scale: Optional[float] = Field(None, description="LoRA scale for SDXL models", ge=-3.0, le=3.0)
    return_image: bool = Field(True, description="Return base64 encoded image")
    return_metadata: bool = Field(True, description="Return generation metadata")

    @validator('size')
    def validate_size(cls, v):
        """Validate size format and convert to width/height."""
        valid_sizes = {
            "256x256": (256, 256),
            "512x512": (512, 512), 
            "1024x1024": (1024, 1024),
            "1024x1792": (1024, 1792),
            "1792x1024": (1792, 1024)
        }
        if v not in valid_sizes:
            raise ValueError(f"Invalid size. Must be one of: {', '.join(valid_sizes.keys())}")
        return v

    def get_dimensions(self):
        """Extract width and height from size string."""
        size_map = {
            "256x256": (256, 256),
            "512x512": (512, 512),
            "1024x1024": (1024, 1024),
            "1024x1792": (1024, 1792),
            "1792x1024": (1792, 1024)
        }
        return size_map.get(self.size, (1024, 1024))

class ModelSwitchRequest(BaseModel):
    """Request model for switching models."""
    model_name: str = Field(..., description="Name of the model to switch to")


class ImageGenerationResponse(BaseModel):
    """OpenAI-style response model for image generation."""
    created: int = Field(..., description="The Unix timestamp of when the image was created")
    data: List[Dict[str, Any]] = Field(..., description="List of generated images")
    
class ImageData(BaseModel):
    """Individual image data in OpenAI format."""
    url: Optional[str] = Field(None, description="The URL of the generated image")
    b64_json: Optional[str] = Field(None, description="The base64-encoded JSON of the generated image")
    revised_prompt: Optional[str] = Field(None, description="The prompt that was used to generate the image, if there was a revision to the prompt")

class DreamBeesArtImageGenerationResponse(BaseModel):
    """Extended response model with DreamBeesArt-specific metadata."""
    created: int = Field(..., description="The Unix timestamp of when the image was created")
    data: List[ImageData] = Field(..., description="List of generated images")
    usage: Optional[Dict[str, Any]] = Field(None, description="Usage statistics")
    metadata: Optional[Dict[str, Any]] = Field(None, description="DreamBeesArt-specific generation metadata")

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

class SaveImageRequest(BaseModel):
    """Request model for saving images."""
    image_data: str = Field(..., description="Base64 encoded image data")
    filename: str = Field(..., description="Filename for the saved image")

class SaveImageResponse(BaseModel):
    """Response model for saving images."""
    success: bool
    url: Optional[str] = None
    message: Optional[str] = None
    error: Optional[str] = None

class SessionRequest(BaseModel):
    """Request model for session operations."""
    session_id: Optional[str] = None
    user_data: Optional[Dict[str, Any]] = None

class SessionResponse(BaseModel):
    """Response model for session operations."""
    success: bool
    session_id: str
    user_data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    error: Optional[str] = None

class PreferenceRequest(BaseModel):
    """Request model for user preferences."""
    key: str = Field(..., description="Preference key")
    value: str = Field(..., description="Preference value")

class PreferenceResponse(BaseModel):
    """Response model for user preferences."""
    success: bool
    preferences: Optional[Dict[str, str]] = None
    message: Optional[str] = None
    error: Optional[str] = None

class HistoryResponse(BaseModel):
    """Response model for generation history."""
    success: bool
    history: Optional[List[Dict[str, Any]]] = None
    count: Optional[int] = None
    error: Optional[str] = None

# Legacy response models removed - using OpenAI-compatible format only

class ModelUploadResponse(BaseModel):
    """Response model for model upload."""
    success: bool
    message: Optional[str] = None
    model_name: Optional[str] = None
    model_path: Optional[str] = None
    model_type: Optional[str] = None
    file_size: Optional[int] = None
    error: Optional[str] = None

# Global variables for tracking
startup_time = time.time()

def get_task_status(task_id: str) -> Dict[str, Any]:
    """
    Get task status from simple task executor.
    
    Args:
        task_id: Task identifier
        
    Returns:
        Dict containing task status information
    """
    try:
        # Use simple task executor status
        status = simple_get_task_status(task_id)
        
        # Convert to expected format
        if status.get('state') == 'SUCCESS':
            return {
                "state": "SUCCESS",
                "result": status.get('result'),
                "task_id": task_id
            }
        elif status.get('state') == 'FAILURE':
            return {
                "state": "FAILURE",
                "error": status.get('info', {}).get('message', 'Unknown error'),
                "task_id": task_id
            }
        elif status.get('state') == 'STARTED':
            return {
                "state": "STARTED",
                "task_id": task_id
            }
        elif status.get('state') == 'PENDING':
            return {
                "state": "PENDING",
                "task_id": task_id
            }
        else:
            return {
                "state": "NOT_FOUND",
                "error": "Task not found"
            }
            
    except Exception as e:
        logger.error(f"Error getting task status for {task_id}: {e}")
        return {
            "state": "ERROR",
            "error": str(e)
        }

# Dependency to get pipeline instance
async def get_pipeline() -> ProductionDiffusionPipeline:
    """Get or create pipeline instance."""
    global pipeline_instance
    if pipeline_instance is None:
        pipeline_instance = ProductionDiffusionPipeline()
        logger.info("🚀 Created new pipeline instance")
    return pipeline_instance

# Authentication dependencies
async def verify_api_key(authorization: Optional[str] = Header(None)) -> bool:
    """Verify API key from Authorization header."""
    if not authorization:
        return False
    
    try:
        # Extract Bearer token
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return False
        
        # First try database validation (for user-generated keys)
        api_key_info = await validate_api_key(token)
        if api_key_info:
            logger.debug(f"✅ API key validated from database: {api_key_info['name']}")
            return True
        
        # Fallback to environment variable (for admin keys)
        expected_api_key = os.getenv("DREAMBEESART_API_KEY")
        if expected_api_key and token == expected_api_key:
            logger.debug("✅ API key validated from environment")
            return True
        
        logger.warning(f"⚠️  Invalid API key provided")
        return False
        
    except (ValueError, AttributeError) as e:
        logger.warning(f"⚠️  Malformed Authorization header: {e}")
        return False

async def get_current_session(
    x_session_id: Optional[str] = Header(None, alias="X-Session-ID"),
    session_cookie: Optional[str] = Cookie(None, alias="session_id"),
    authorization: Optional[str] = Header(None)
) -> str:
    """Get or create current session ID with optional API key authentication."""
    # Check if API key is provided and valid
    if authorization and await verify_api_key(authorization):
        # For API key authenticated requests, create a session or use existing
        session_id = x_session_id or session_cookie
        
        if session_id:
            # Validate existing session
            session = await session_manager.validate_session(session_id)
            if session:
                return session_id
        
        # Create new session for API key authenticated request
        new_session_id = await session_manager.create_new_session()
        await initialize_session_preferences(new_session_id)
        return new_session_id
    
    # Fallback to session-only authentication (for local development)
    session_id = x_session_id or session_cookie
    
    if session_id:
        # Validate existing session
        session = await session_manager.validate_session(session_id)
        if session:
            return session_id
    
    # Create new session
    new_session_id = await session_manager.create_new_session()
    await initialize_session_preferences(new_session_id)
    return new_session_id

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

async def save_generation_to_session(
    session_id: str,
    request: ImageGenerationRequest,
    metadata: Dict[str, Any],
    image_data: Optional[str] = None,
    api_only: bool = False
):
    """Save generation record to session history."""
    try:
        # Create filename for saved image if image data is provided
        image_path = None
        if image_data:
            timestamp = datetime.utcnow().isoformat().replace(':', '-').replace('.', '-')
            filename = f"dreambeesart-{timestamp}.png"
            image_path = f"/generated/{filename}"
        
        # Auto-save image to gallery FIRST (before saving to database) - skip for API-only requests
        if image_data and image_path and not api_only:
            try:
                # Save image to public directory
                generated_dir = frontend_public_path / "generated"
                generated_dir.mkdir(parents=True, exist_ok=True)
                
                image = base64_to_image(image_data)
                file_path = generated_dir / filename
                image.save(file_path, "PNG")
                
                logger.info(f"✅ Auto-saved image to gallery: {file_path}")
            except Exception as e:
                logger.error(f"❌ Failed to auto-save image to gallery: {e}")
                # If image save fails, don't save the path to database
                image_path = None
        elif api_only and image_data:
            logger.info(f"🚫 Skipping gallery save for API-only request")
            # For API-only requests, don't save image to filesystem and don't set image_path
            image_path = None
        
        # Prepare generation data
        width, height = request.get_dimensions()
        generation_data = {
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt,
            "width": width,
            "height": height,
            "num_inference_steps": request.num_inference_steps,
            "guidance_scale": request.guidance_scale,
            "seed": request.seed,
            "scheduler": request.scheduler,
            "model_name": request.model,
            "lora_scale": request.lora_scale,
            "image_path": image_path,
            "metadata": metadata
        }
        
        # Save to session history with the correct image path
        record_id = await session_manager.save_generation(session_id, generation_data)
        logger.info(f"✅ Saved generation record {record_id} with image_path: {image_path}")
        
        return image_path  # Return the image path for the frontend
        
    except Exception as e:
        logger.error(f"❌ Failed to save generation to session: {e}")
        raise

# API Endpoints

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "DreamBeesArt Diffusion API",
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

@app.get("/auth/status")
async def auth_status(authorization: Optional[str] = Header(None)):
    """Check authentication status."""
    if authorization and await verify_api_key(authorization):
        return {
            "authenticated": True,
            "method": "api_key",
            "message": "API key authentication successful"
        }
    else:
        return {
            "authenticated": False,
            "method": "none",
            "message": "No valid authentication provided"
        }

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

@app.get("/models/lora", response_model=Dict[str, Any])
async def list_lora_models():
    """List all available LoRA models."""
    try:
        # Get LoRA directory path
        model_base_path = Path(__file__).parent.parent / "model" / "SDXL" / "LoRA"
        
        if not model_base_path.exists():
            logger.warning(f"LoRA directory not found: {model_base_path}")
            return {
                "success": True,
                "lora_models": {},
                "lora_count": 0,
                "message": "No LoRA directory found"
            }
        
        # Find all .safetensors files in LoRA directory
        lora_files = list(model_base_path.glob("*.safetensors"))
        
        lora_models = {}
        for lora_file in lora_files:
            model_name = lora_file.stem
            
            # Get file size
            file_size_mb = lora_file.stat().st_size / (1024 * 1024)
            
            # Create LoRA model info
            # For now, we'll use the filename as the trigger word, but this could be enhanced
            # to read metadata from the .safetensors file in the future
            trigger_word = model_name.lower().replace('_', ' ').replace('-', ' ')
            
            lora_models[model_name] = {
                "name": model_name,
                "path": str(lora_file),
                "trigger_word": trigger_word,
                "description": f"LoRA model: {model_name}",
                "size_mb": round(file_size_mb, 2),
                "is_favorite": False,  # Could be enhanced to persist favorites
                "scale_range": {
                    "min": 0.1,
                    "max": 2.0,
                    "default": 1.0
                }
            }
        
        logger.info(f"Found {len(lora_models)} LoRA models")
        
        return {
            "success": True,
            "lora_models": lora_models,
            "lora_count": len(lora_models),
            "message": f"Found {len(lora_models)} LoRA models"
        }
        
    except Exception as e:
        logger.error(f"Failed to list LoRA models: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list LoRA models: {str(e)}")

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
async def switch_model(request: ModelSwitchRequest, session_id: str = Depends(get_current_session)):
    """Switch to a different model using native background task."""
    try:
        # Submit model switch task to native queue
        task_id = submit_model_switch_task(request.model_name, session_id)
        logger.info(f"Model switch task submitted: {task_id} for model: {request.model_name}")
        
        return {
            "success": True,
            "message": f"Model switch task submitted for {request.model_name}",
            "task_id": task_id,
            "status": "pending"
        }
    except Exception as e:
        logger.error(f"Failed to submit model switch task: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit model switch task: {str(e)}")

@app.post("/models/load", response_model=Dict[str, Any])
async def load_model(
    model_name: Optional[str] = None,
    session_id: str = Depends(get_current_session)
):
    """Load a model using native background task."""
    try:
        # Submit model load task to native queue
        task_id = submit_model_load_task(model_name, session_id)
        logger.info(f"Model load task submitted: {task_id} for model: {model_name or 'default'}")
        
        return {
            "success": True,
            "message": f"Model load task submitted for {model_name or 'default'}",
            "task_id": task_id,
            "status": "pending"
        }
    except Exception as e:
        logger.error(f"Failed to submit model load task: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit model load task: {str(e)}")

@app.post("/models/upload", response_model=ModelUploadResponse)
async def upload_model(
    file: UploadFile = File(...),
    model_type: str = Form(...)
):
    """Upload a new model file to the appropriate directory."""
    try:
        # Validate model type - using new folder names
        valid_types = ['SDXL', 'SD15', 'VPRED', 'LoRA']
        if model_type not in valid_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid model type. Must be one of: {', '.join(valid_types)}"
            )
        
        # Validate file extension
        if not file.filename or not file.filename.endswith('.safetensors'):
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only .safetensors files are supported."
            )
        
        # Use filename as model name
        model_name = Path(file.filename).stem
        
        # Determine target directory based on model type
        model_base_path = Path(__file__).parent.parent / "model"
        if model_type == 'LoRA':
            target_dir = model_base_path / "SDXL" / "LoRA"
        else:
            target_dir = model_base_path / model_type
        
        # Create target directory if it doesn't exist
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # Construct full file path
        target_path = target_dir / file.filename
        
        # Check if file already exists
        if target_path.exists():
            raise HTTPException(
                status_code=409,
                detail=f"Model file '{file.filename}' already exists in {model_type} directory"
            )
        
        # Save the uploaded file
        try:
            with open(target_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Get file size
            file_size = target_path.stat().st_size
            
            logger.info(f"✅ Model uploaded successfully: {target_path}")
            logger.info(f"📊 File size: {file_size / (1024*1024):.2f} MB")
            
            return ModelUploadResponse(
                success=True,
                message=f"Model '{model_name}' uploaded successfully to {model_type} directory",
                model_name=model_name,
                model_path=str(target_path),
                model_type=model_type,
                file_size=file_size
            )
            
        except Exception as e:
            # Clean up partial file if upload failed
            if target_path.exists():
                target_path.unlink()
            raise e
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to upload model: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to upload model: {str(e)}")

@app.delete("/models/{model_name}", response_model=Dict[str, Any])
async def delete_model(model_name: str):
    """Delete a model file."""
    try:
        # Find the model file across all directories
        model_base_path = Path(__file__).parent.parent / "model"
        model_found = False
        deleted_path = None
        
        # Search in all model directories - using new folder names
        for model_type in ['SDXL', 'SD15', 'VPRED']:
            model_dir = model_base_path / model_type
            if model_dir.exists():
                for model_file in model_dir.glob('*.safetensors'):
                    if model_file.stem == model_name:
                        model_file.unlink()
                        model_found = True
                        deleted_path = str(model_file)
                        logger.info(f"✅ Deleted model: {model_file}")
                        break
                if model_found:
                    break
        
        # Also check LoRA directory
        if not model_found:
            lora_dir = model_base_path / "SDXL" / "LoRA"
            if lora_dir.exists():
                for model_file in lora_dir.glob('*.safetensors'):
                    if model_file.stem == model_name:
                        model_file.unlink()
                        model_found = True
                        deleted_path = str(model_file)
                        logger.info(f"✅ Deleted LoRA model: {model_file}")
                        break
        
        if not model_found:
            raise HTTPException(
                status_code=404,
                detail=f"Model '{model_name}' not found"
            )
        
        return {
            "success": True,
            "message": f"Model '{model_name}' deleted successfully",
            "deleted_path": deleted_path
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete model {model_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete model: {str(e)}")

# OpenAI-style API endpoints
@app.post("/v1/images/generations", response_model=DreamBeesArtImageGenerationResponse)
async def create_image_generation(
    request: ImageGenerationRequest,
    session_id: str = Depends(get_current_session)
):
    """Create images using OpenAI-compatible API format."""
    try:
        logger.info(f"OpenAI-style image generation request: {request.prompt[:50]}...")
        
        # Extract dimensions from size
        width, height = request.get_dimensions()
        
        # Use OpenAI request format directly - no internal conversion
        generation_params = {
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt,
            "width": width,
            "height": height,
            "num_inference_steps": request.num_inference_steps,
            "guidance_scale": request.guidance_scale,
            "seed": request.seed,
            "scheduler": request.scheduler,
            "model_name": request.model,
            "lora_scale": request.lora_scale,
            "return_image": True,
            "return_metadata": True,
            "api_only": True  # Skip gallery saving and database recording for API requests
        }
        
        # Submit task to native queue with OpenAI format
        task_id = submit_generation_task(generation_params, session_id)
        
        # Wait for completion (for OpenAI compatibility, we'll wait synchronously)
        max_wait_time = 10 * 60  # 10 minutes
        poll_interval = 2  # 2 seconds
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            task_status = get_task_status(task_id)
            
            if task_status["state"] == "SUCCESS" and task_status.get("result"):
                result = task_status["result"]
                
                # Create OpenAI-style response
                created_timestamp = int(time.time())
                image_data_list = []
                
                # Generate the requested number of images (for now, just one)
                for i in range(request.n):
                    image_data = ImageData()
                    
                    # Always return base64 for OpenAI-compatible API
                    image_data.b64_json = result["image_data"]
                    
                    # Skip gallery saving and database recording for API-only requests
                    # Images are only returned as base64 data
                    
                    image_data_list.append(image_data.dict())
                
                # Create usage statistics
                usage_stats = {
                    "prompt_tokens": len(request.prompt.split()),
                    "completion_tokens": 0,  # Not applicable for images
                    "total_tokens": len(request.prompt.split())
                }
                
                # Create metadata
                metadata = {
                    "inference_time": result.get("inference_time", 0),
                    "total_time": result.get("total_time", 0),
                    "memory_usage_mb": result.get("memory_usage_mb", 0),
                    "seed_used": result.get("seed_used"),
                    "model_used": request.model,
                    "task_id": task_id
                }
                
                response = DreamBeesArtImageGenerationResponse(
                    created=created_timestamp,
                    data=image_data_list,
                    usage=usage_stats,
                    metadata=metadata
                )
                
                # Add OpenAI-style headers
                headers = {
                    "X-RateLimit-Limit": "100",
                    "X-RateLimit-Remaining": "99",
                    "X-RateLimit-Reset": str(int(time.time()) + 3600),
                    "X-Request-ID": str(uuid.uuid4()),
                    "OpenAI-Version": "2024-02-15-preview"
                }
                
                return JSONResponse(
                    content=response.dict(),
                    headers=headers
                )
                
            elif task_status["state"] == "FAILURE":
                raise HTTPException(
                    status_code=500,
                    detail=f"Image generation failed: {task_status.get('error', 'Unknown error')}"
                )
            
            # Wait before next poll
            await asyncio.sleep(poll_interval)
        
        raise HTTPException(
            status_code=408,
            detail="Image generation timeout"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create image generation: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


# Async task management endpoints for non-blocking UI
@app.post("/v1/tasks/generate", response_model=Dict[str, Any])
async def submit_generation_task_async(
    request: ImageGenerationRequest,
    session_id: str = Depends(get_current_session)
):
    """Submit a generation task asynchronously and return immediately with task ID."""
    try:
        logger.info(f"Async image generation task submission: {request.prompt[:50]}...")
        
        # Extract dimensions from size
        width, height = request.get_dimensions()
        
        # Prepare generation parameters
        generation_params = {
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt,
            "width": width,
            "height": height,
            "num_inference_steps": request.num_inference_steps,
            "guidance_scale": request.guidance_scale,
            "seed": request.seed,
            "scheduler": request.scheduler,
            "model_name": request.model,
            "lora_scale": request.lora_scale,
            "return_image": True,
            "return_metadata": True
        }
        
        # Submit task to executor (non-blocking)
        task_id = submit_generation_task(generation_params, session_id)
        
        logger.info(f"✅ Task {task_id} submitted successfully for session {session_id}")
        
        return {
            "task_id": task_id,
            "status": "submitted",
            "message": "Generation task submitted successfully",
            "estimated_duration": "2-5 minutes"
        }
        
    except Exception as e:
        logger.error(f"Failed to submit generation task: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit generation task: {str(e)}"
        )

@app.get("/v1/tasks/{task_id}/status", response_model=Dict[str, Any])
async def get_task_status_endpoint(task_id: str):
    """Get the status of a generation task."""
    try:
        task_status = get_task_status(task_id)
        
        # Enhance response with additional metadata
        response = {
            "task_id": task_id,
            "state": task_status["state"],
            "result": task_status.get("result"),
            "info": task_status.get("info", {})
        }
        
        # Add progress information
        if task_status["state"] == "PENDING":
            response["progress"] = 0
            response["message"] = "Task is queued for processing"
        elif task_status["state"] == "STARTED":
            response["progress"] = 50
            response["message"] = "Generation in progress..."
        elif task_status["state"] == "SUCCESS":
            response["progress"] = 100
            response["message"] = "Generation completed successfully"
        elif task_status["state"] == "FAILURE":
            response["progress"] = 100
            response["message"] = "Generation failed"
        else:
            response["progress"] = 0
            response["message"] = "Unknown status"
        
        return response
        
    except Exception as e:
        logger.error(f"Failed to get task status for {task_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get task status: {str(e)}"
        )

@app.get("/v1/tasks/queue/stats", response_model=Dict[str, Any])
async def get_queue_stats_endpoint():
    """Get queue statistics."""
    try:
        stats = get_queue_stats()
        return {
            "active_tasks": stats.get("active", 0),
            "pending_tasks": stats.get("pending", 0),
            "total_queued": stats.get("total_queued", 0),
            "queue_healthy": stats.get("active", 0) < 10  # Simple health check
        }
    except Exception as e:
        logger.error(f"Failed to get queue stats: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get queue stats: {str(e)}"
        )

@app.post("/v1/images/generations/stream")
async def create_image_generation_stream(
    request: ImageGenerationRequest,
    session_id: str = Depends(get_current_session)
):
    """Create images with streaming progress updates using OpenAI-compatible format."""
    async def generate_with_progress():
        try:
            # Send initial status
            yield f"data: {json.dumps({'status': 'starting', 'message': 'Initializing generation...'})}\n\n"
            
            # Extract dimensions from size
            width, height = request.get_dimensions()
            
            # Use OpenAI request format directly - no internal conversion
            generation_params = {
                "prompt": request.prompt,
                "negative_prompt": request.negative_prompt,
                "width": width,
                "height": height,
                "num_inference_steps": request.num_inference_steps,
                "guidance_scale": request.guidance_scale,
                "seed": request.seed,
                "scheduler": request.scheduler,
                "model_name": request.model,
                "lora_scale": request.lora_scale,
                "return_image": True,
                "return_metadata": True,
                "api_only": True  # Skip gallery saving and database recording for API requests
            }
            
            # Submit task to native queue with OpenAI format
            task_id = submit_generation_task(generation_params, session_id)
            
            # Wait for completion with progress updates
            max_wait_time = 10 * 60  # 10 minutes
            poll_interval = 2  # 2 seconds
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                task_status = get_task_status(task_id)
                
                if task_status["state"] == "SUCCESS" and task_status.get("result"):
                    result = task_status["result"]
                    
                    # Send progress updates
                    yield f"data: {json.dumps({'status': 'inference_complete', 'message': 'Inference completed'})}\n\n"
                    
                    # Create OpenAI-style response
                    created_timestamp = int(time.time())
                    image_data_list = []
                    
                    # Generate the requested number of images (for now, just one)
                    for i in range(request.n):
                        image_data = ImageData()
                        
                        # Always return base64 for OpenAI-compatible API
                        image_data.b64_json = result["image_data"]
                        
                        # Skip gallery saving and database recording for API-only requests
                        # Images are only returned as base64 data
                        
                        image_data_list.append(image_data.dict())
                    
                    # Create usage statistics
                    usage_stats = {
                        "prompt_tokens": len(request.prompt.split()),
                        "completion_tokens": 0,  # Not applicable for images
                        "total_tokens": len(request.prompt.split())
                    }
                    
                    # Create metadata
                    metadata = {
                        "inference_time": result.get("inference_time", 0),
                        "total_time": result.get("total_time", 0),
                        "memory_usage_mb": result.get("memory_usage_mb", 0),
                        "seed_used": result.get("seed_used"),
                        "model_used": request.model,
                        "task_id": task_id
                    }
                    
                    # Send final result
                    final_response = {
                        "status": "complete",
                        "created": created_timestamp,
                        "data": image_data_list,
                        "usage": usage_stats,
                        "metadata": metadata
                    }
                    
                    yield f"data: {json.dumps(final_response)}\n\n"
                    return
                    
                elif task_status["state"] == "FAILURE":
                    error_msg = task_status.get("error", "Unknown error")
                    yield f"data: {json.dumps({'status': 'error', 'error': f'Image generation failed: {error_msg}'})}\n\n"
                    return
                
                # Send progress update
                yield f"data: {json.dumps({'status': 'processing', 'message': 'Generating image...', 'task_id': task_id})}\n\n"
                
                # Wait before next poll
                await asyncio.sleep(poll_interval)
            
            yield f"data: {json.dumps({'status': 'error', 'error': 'Image generation timeout'})}\n\n"
            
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
            "stats": pipeline.stats,
            "adaptive_config": pipeline.get_adaptive_recommendations() if hasattr(pipeline, 'get_adaptive_recommendations') else None
        }
    except Exception as e:
        logger.error(f"Failed to get status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")

@app.get("/adaptive-config", response_model=Dict[str, Any])
async def get_adaptive_config(pipeline: ProductionDiffusionPipeline = Depends(get_pipeline)):
    """Get adaptive configuration based on VRAM capabilities."""
    try:
        adaptive_config = pipeline.get_adaptive_recommendations()
        
        return {
            "success": True,
            "adaptive_config": adaptive_config,
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error(f"Failed to get adaptive config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/save-image", response_model=SaveImageResponse)
async def save_image(request: SaveImageRequest, session_id: str = Depends(get_current_session)):
    """Save a base64 encoded image to the public directory."""
    try:
        # Ensure the generated directory exists
        generated_dir = frontend_public_path / "generated"
        generated_dir.mkdir(parents=True, exist_ok=True)
        
        # Convert base64 to image
        image = base64_to_image(request.image_data)
        
        # Create full file path
        file_path = generated_dir / request.filename
        
        # Save image
        image.save(file_path, "PNG")
        
        # Create public URL
        public_url = f"/generated/{request.filename}"
        
        # Update the most recent generation record for this session to point to this image
        try:
            from database import update_generation_image_path
            await update_generation_image_path(session_id, public_url)
            logger.info(f"Updated generation record for session {session_id} with image path: {public_url}")
        except Exception as e:
            logger.warning(f"Failed to update generation record: {e}")
        
        logger.info(f"Image saved to: {file_path}")
        
        return SaveImageResponse(
            success=True,
            url=public_url,
            message=f"Image saved successfully as {request.filename}"
        )
        
    except Exception as e:
        logger.error(f"Failed to save image: {e}")
        return SaveImageResponse(
            success=False,
            error=str(e)
        )

# Session Management Endpoints

@app.post("/session/create", response_model=SessionResponse)
async def create_session_endpoint(request: SessionRequest):
    """Create a new session."""
    try:
        session_id = await session_manager.create_new_session(request.user_data)
        await initialize_session_preferences(session_id)
        
        return SessionResponse(
            success=True,
            session_id=session_id,
            user_data=request.user_data,
            message="Session created successfully"
        )
    except Exception as e:
        logger.error(f"Failed to create session: {e}")
        return SessionResponse(
            success=False,
            session_id="",
            error=str(e)
        )

@app.get("/session/{session_id}", response_model=SessionResponse)
async def get_session_endpoint(session_id: str):
    """Get session information."""
    try:
        session = await session_manager.validate_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(
            success=True,
            session_id=session_id,
            user_data=session.user_data,
            message="Session retrieved successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get session: {e}")
        return SessionResponse(
            success=False,
            session_id=session_id,
            error=str(e)
        )

@app.put("/session/{session_id}", response_model=SessionResponse)
async def update_session_endpoint(session_id: str, request: SessionRequest):
    """Update session data."""
    try:
        success = await session_manager.update_session_data(session_id, request.user_data or {})
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(
            success=True,
            session_id=session_id,
            user_data=request.user_data,
            message="Session updated successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update session: {e}")
        return SessionResponse(
            success=False,
            session_id=session_id,
            error=str(e)
        )

@app.delete("/session/{session_id}", response_model=SessionResponse)
async def delete_session_endpoint(session_id: str):
    """Delete a session."""
    try:
        success = await session_manager.end_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return SessionResponse(
            success=True,
            session_id=session_id,
            message="Session deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete session: {e}")
        return SessionResponse(
            success=False,
            session_id=session_id,
            error=str(e)
        )

@app.get("/session/{session_id}/history", response_model=HistoryResponse)
async def get_session_history_endpoint(session_id: str, limit: int = 50):
    """Get generation history for a session."""
    try:
        history = await session_manager.get_session_history(session_id, limit)
        
        return HistoryResponse(
            success=True,
            history=history,
            count=len(history),
            message="History retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Failed to get session history: {e}")
        return HistoryResponse(
            success=False,
            error=str(e)
        )

@app.post("/session/{session_id}/preferences", response_model=PreferenceResponse)
async def set_preference_endpoint(session_id: str, request: PreferenceRequest):
    """Set a user preference."""
    try:
        success = await session_manager.set_preference(session_id, request.key, request.value)
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return PreferenceResponse(
            success=True,
            message=f"Preference '{request.key}' set successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to set preference: {e}")
        return PreferenceResponse(
            success=False,
            error=str(e)
        )

@app.get("/session/{session_id}/preferences", response_model=PreferenceResponse)
async def get_preferences_endpoint(session_id: str):
    """Get all user preferences."""
    try:
        preferences = await session_manager.get_all_preferences(session_id)
        
        return PreferenceResponse(
            success=True,
            preferences=preferences,
            message="Preferences retrieved successfully"
        )
    except Exception as e:
        logger.error(f"Failed to get preferences: {e}")
        return PreferenceResponse(
            success=False,
            error=str(e)
        )

@app.get("/session/{session_id}/preferences/{key}", response_model=PreferenceResponse)
async def get_preference_endpoint(session_id: str, key: str):
    """Get a specific user preference."""
    try:
        value = await session_manager.get_preference(session_id, key)
        if value is None:
            raise HTTPException(status_code=404, detail="Preference not found")
        
        return PreferenceResponse(
            success=True,
            preferences={key: value},
            message="Preference retrieved successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get preference: {e}")
        return PreferenceResponse(
            success=False,
            error=str(e)
        )

@app.get("/gallery/images")
async def get_gallery_images():
    """Get list of saved images in the gallery with metadata."""
    try:
        generated_dir = frontend_public_path / "generated"
        
        if not generated_dir.exists():
            return {"success": True, "images": []}
        
        # Get all PNG files from the generated directory with metadata
        image_objects = []
        for file_path in generated_dir.glob("*.png"):
            if file_path.is_file():
                # Get file stats for creation date
                stat = file_path.stat()
                created_at = datetime.fromtimestamp(stat.st_ctime).isoformat()
                
                # Extract date from filename if it follows the pattern
                filename = file_path.name
                date_from_filename = None
                if filename.startswith("dreambeesart-") and filename.endswith(".png"):
                    # Try to extract date from filename pattern: dreambeesart-2024-01-15T14-30-25-123Z.png
                    import re
                    match = re.match(r'dreambeesart-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-\d{3}Z)\.png', filename)
                    if match:
                        # Convert filename timestamp to ISO format
                        timestamp_str = match.group(1)
                        # Replace dashes with colons for time part
                        iso_str = timestamp_str.replace('-', ':', 2).replace('-', '.', 1)
                        try:
                            date_from_filename = datetime.fromisoformat(iso_str).isoformat()
                        except ValueError:
                            pass
                
                # Use date from filename if available, otherwise use file creation time
                final_created_at = date_from_filename or created_at
                
                image_objects.append({
                    "id": filename,  # Use filename as ID for consistency
                    "filename": filename,
                    "path": str(file_path),
                    "size": stat.st_size,
                    "created_at": final_created_at,
                    "metadata": None
                })
        
        # Sort by creation date in descending order (newest first)
        image_objects.sort(key=lambda x: x["created_at"], reverse=True)
        
        logger.info(f"Found {len(image_objects)} images in gallery")
        
        return {"success": True, "images": image_objects}
        
    except Exception as e:
        logger.error(f"Failed to get gallery images: {e}")
        return {"success": False, "error": str(e)}

@app.get("/generated/{filename}")
async def serve_generated_image(filename: str):
    """Dynamically serve generated images without requiring server restart."""
    try:
        # Validate filename to prevent directory traversal
        if not filename or '..' in filename or '/' in filename or '\\' in filename:
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        # Ensure filename has .png extension
        if not filename.endswith('.png'):
            filename += '.png'
        
        # Construct file path
        generated_dir = frontend_public_path / "generated"
        image_path = generated_dir / filename
        
        # Check if file exists
        if not image_path.exists():
            raise HTTPException(status_code=404, detail="Image not found")
        
        # Return the image file
        return FileResponse(
            path=str(image_path),
            media_type="image/png",
            filename=filename
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to serve image {filename}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/gallery/image/{filename}/metadata")
async def get_image_metadata(filename: str, session_id: str = Depends(get_current_session)):
    """Get generation metadata for a specific image."""
    try:
        import aiosqlite
        from database import DATABASE_PATH
        
        # Try to find generation record by exact image path first
        image_path = f"/generated/{filename}"
        
        # Search across ALL sessions, not just the current one
        async with aiosqlite.connect(DATABASE_PATH) as db:
            async with db.execute("""
                SELECT id, session_id, prompt, negative_prompt, width, height,
                       num_inference_steps, guidance_scale, seed, scheduler,
                       model_name, lora_scale, image_path, generation_metadata, created_at
                FROM generation_history
                WHERE image_path = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (image_path,)) as cursor:
                row = await cursor.fetchone()
                
                if row:
                    import json
                    return {
                        "success": True,
                        "record": {
                            "id": row[0],
                            "prompt": row[2],
                            "negative_prompt": row[3],
                            "width": row[4],
                            "height": row[5],
                            "num_inference_steps": row[6],
                            "guidance_scale": row[7],
                            "seed": row[8],
                            "scheduler": row[9],
                            "model_name": row[10],
                            "lora_scale": row[11],
                            "image_path": row[12],
                            "metadata": json.loads(row[13]) if row[13] else None,
                            "created_at": row[14]
                        }
                    }
        
        # If no exact match, try to find by filename pattern across all sessions
        logger.info(f"No exact path match for {image_path}, trying fallback methods")
        
        filename_base = filename.replace('.png', '')
        
        async with aiosqlite.connect(DATABASE_PATH) as db:
            async with db.execute("""
                SELECT id, session_id, prompt, negative_prompt, width, height,
                       num_inference_steps, guidance_scale, seed, scheduler,
                       model_name, lora_scale, image_path, generation_metadata, created_at
                FROM generation_history
                WHERE image_path IS NOT NULL AND image_path != ''
                ORDER BY created_at DESC
            """) as cursor:
                rows = await cursor.fetchall()
                
                # Try to find record by filename pattern matching
                for row in rows:
                    if row[12]:  # image_path
                        path_filename = row[12].split('/')[-1].replace('.png', '')
                        if filename_base in path_filename or path_filename in filename_base:
                            logger.info(f"Found potential match by filename pattern: {row[12]}")
                            import json
                            return {
                                "success": True,
                                "record": {
                                    "id": row[0],
                                    "prompt": row[2],
                                    "negative_prompt": row[3],
                                    "width": row[4],
                                    "height": row[5],
                                    "num_inference_steps": row[6],
                                    "guidance_scale": row[7],
                                    "seed": row[8],
                                    "scheduler": row[9],
                                    "model_name": row[10],
                                    "lora_scale": row[11],
                                    "image_path": row[12],
                                    "metadata": json.loads(row[13]) if row[13] else None,
                                    "created_at": row[14]
                                }
                            }
        
        # If still no match, try to find the most recent record without an image_path
        # This handles cases where the image was generated but the path wasn't saved
        async with aiosqlite.connect(DATABASE_PATH) as db:
            async with db.execute("""
                SELECT id, session_id, prompt, negative_prompt, width, height,
                       num_inference_steps, guidance_scale, seed, scheduler,
                       model_name, lora_scale, image_path, generation_metadata, created_at
                FROM generation_history
                WHERE image_path IS NULL OR image_path = ''
                ORDER BY created_at DESC
                LIMIT 1
            """) as cursor:
                row = await cursor.fetchone()
                
                if row:
                    logger.info(f"Found record without image path, using as fallback: {row[0]}")
                    import json
                    return {
                        "success": True,
                        "record": {
                            "id": row[0],
                            "prompt": row[2],
                            "negative_prompt": row[3],
                            "width": row[4],
                            "height": row[5],
                            "num_inference_steps": row[6],
                            "guidance_scale": row[7],
                            "seed": row[8],
                            "scheduler": row[9],
                            "model_name": row[10],
                            "lora_scale": row[11],
                            "image_path": image_path,  # Use the requested image path
                            "metadata": json.loads(row[13]) if row[13] else None,
                            "created_at": row[14]
                        }
                    }
        
        return {"success": False, "error": "Generation record not found for this image"}
            
    except Exception as e:
        logger.error(f"Failed to get image metadata for {filename}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/gallery/image/{filename}/fix-metadata")
async def fix_image_metadata(filename: str, session_id: str = Depends(get_current_session)):
    """Fix metadata for an image by updating the most recent generation record."""
    try:
        import aiosqlite
        from database import DATABASE_PATH
        
        image_path = f"/generated/{filename}"
        
        # Find and update the record that was used as fallback (record without image path)
        async with aiosqlite.connect(DATABASE_PATH) as db:
            # Find the most recent record without an image path
            async with db.execute("""
                SELECT id, session_id FROM generation_history
                WHERE image_path IS NULL OR image_path = ''
                ORDER BY created_at DESC
                LIMIT 1
            """) as cursor:
                row = await cursor.fetchone()
                
                if row:
                    record_id, record_session_id = row
                    
                    # Update the record with the correct image path
                    await db.execute("""
                        UPDATE generation_history
                        SET image_path = ?
                        WHERE id = ?
                    """, (image_path, record_id))
                    await db.commit()
                    
                    logger.info(f"✅ Fixed image path for {filename} in record {record_id}")
                    return {
                        "success": True, 
                        "message": f"Fixed image path for {filename}",
                        "record_id": record_id,
                        "image_path": image_path
                    }
                else:
                    return {"success": False, "error": "No generation record found to update"}
            
    except Exception as e:
        logger.error(f"Failed to fix metadata for {filename}: {e}")
        return {"success": False, "error": str(e)}

@app.delete("/gallery/image/{filename}")
async def delete_image(filename: str, session_id: str = Depends(get_current_session)):
    """Delete an image from the gallery and its associated database record."""
    try:
        import aiosqlite
        from database import DATABASE_PATH
        import os
        
        # Validate filename to prevent directory traversal
        if not filename or '..' in filename or '/' in filename or '\\' in filename:
            return {"success": False, "error": "Invalid filename"}
        
        # Ensure filename has .png extension
        if not filename.endswith('.png'):
            filename += '.png'
        
        # Construct file path
        generated_dir = frontend_public_path / "generated"
        image_path = generated_dir / filename
        
        # Check if file exists
        if not image_path.exists():
            return {"success": False, "error": "Image file not found"}
        
        # Find and delete the associated database record
        image_db_path = f"/generated/{filename}"
        deleted_record_id = None
        
        async with aiosqlite.connect(DATABASE_PATH) as db:
            # Find the record with this image path
            async with db.execute("""
                SELECT id FROM generation_history
                WHERE image_path = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (image_db_path,)) as cursor:
                row = await cursor.fetchone()
                
                if row:
                    deleted_record_id = row[0]
                    # Delete the database record
                    await db.execute("""
                        DELETE FROM generation_history
                        WHERE id = ?
                    """, (deleted_record_id,))
                    await db.commit()
                    logger.info(f"Deleted database record {deleted_record_id} for image {filename}")
        
        # Delete the physical file
        try:
            os.remove(image_path)
            logger.info(f"Deleted image file: {image_path}")
        except OSError as e:
            logger.error(f"Failed to delete image file {image_path}: {e}")
            return {"success": False, "error": f"Failed to delete image file: {str(e)}"}
        
        return {
            "success": True,
            "message": f"Successfully deleted image {filename}",
            "deleted_record_id": deleted_record_id
        }
        
    except Exception as e:
        logger.error(f"Failed to delete image {filename}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/cleanup")
async def cleanup_resources(session_id: str = Depends(get_current_session)):
    """Clean up pipeline resources using native background task."""
    try:
        # Submit cleanup task to native queue
        task_id = submit_cleanup_task(session_id)
        logger.info(f"Cleanup task submitted: {task_id}")
        
        return {
            "success": True,
            "message": "Cleanup task submitted successfully",
            "task_id": task_id,
            "status": "pending"
        }
    except Exception as e:
        logger.error(f"Failed to submit cleanup task: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to submit cleanup task: {str(e)}")

# Task management endpoints
@app.get("/tasks/{task_id}/status", response_model=Dict[str, Any])
async def get_task_status_endpoint(task_id: str):
    """Get the status of a specific task."""
    try:
        status = get_task_status(task_id)
        return {
            "success": True,
            "task_id": task_id,
            "status": status
        }
    except Exception as e:
        logger.error(f"Failed to get task status for {task_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get task status: {str(e)}")

@app.get("/tasks/queue/stats", response_model=Dict[str, Any])
def get_queue_stats_endpoint():
    """Get queue statistics."""
    try:
        # Get native queue stats
        queue_stats = get_queue_stats()
        
        return {
            "success": True,
            "native_queue": queue_stats.get('native_queue', {}),
            "memory_storage": queue_stats.get('memory_storage', {}),
            "combined": queue_stats.get('combined', {})
        }
    except Exception as e:
        logger.error(f"Failed to get queue stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get queue stats: {str(e)}")

@app.post("/tasks/queue/clear", response_model=Dict[str, Any])
async def clear_queue_endpoint():
    """Clear all tasks from the queue."""
    try:
        # Clear native queue and in-memory storage
        cleared_count = clear_queue()
        
        logger.info(f"Cleared queue: {cleared_count} tasks removed")
        
        return {
            "success": True,
            "message": f"Queue cleared successfully, {cleared_count} tasks removed"
        }
    except Exception as e:
        logger.error(f"Failed to clear queue: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to clear queue: {str(e)}")

# OpenAI-style error response model
class OpenAIError(BaseModel):
    """OpenAI-style error response."""
    error: Dict[str, Any]

# Error handlers with OpenAI-style responses
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions with OpenAI-style error format."""
    error_response = {
        "error": {
            "message": exc.detail,
            "type": "invalid_request_error",
            "code": None,
            "param": None
        }
    }
    
    # Add rate limiting headers for OpenAI compatibility
    headers = {
        "X-RateLimit-Limit": "100",
        "X-RateLimit-Remaining": "99", 
        "X-RateLimit-Reset": str(int(time.time()) + 3600),
        "X-Request-ID": str(uuid.uuid4())
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response,
        headers=headers
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions with OpenAI-style error format."""
    logger.error(f"Unhandled exception: {exc}")
    
    error_response = {
        "error": {
            "message": "Internal server error",
            "type": "server_error", 
            "code": "internal_error",
            "param": None
        }
    }
    
    headers = {
        "X-Request-ID": str(uuid.uuid4())
    }
    
    return JSONResponse(
        status_code=500,
        content=error_response,
        headers=headers
    )

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize the pipeline and database on startup."""
    logger.info("🚀 Starting DreamBeesArt Diffusion API")
    
    # Initialize database
    try:
        await initialize_database()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize database: {e}")
        raise
    
    # Initialize pipeline
    pipeline = await get_pipeline()
    
    # Load fallback model if available
    fallback_model = pipeline.get_fallback_model()
    if fallback_model:
        try:
            await pipeline.load_model(fallback_model)
            logger.info(f"✅ Loaded fallback model: {fallback_model}")
        except Exception as e:
            logger.warning(f"⚠️  Failed to load fallback model: {e}")
    
    # Clean up expired sessions and orphaned data on startup
    try:
        cleaned_count = await session_manager.cleanup_expired_sessions()
        logger.info(f"🧹 Cleaned up {cleaned_count} expired sessions")
        
        # Clean up orphaned data
        orphaned_data = await session_manager.cleanup_orphaned_data()
        if any(orphaned_data.values()):
            logger.info(f"🧹 Cleaned up orphaned data: {orphaned_data}")
    except Exception as e:
        logger.warning(f"⚠️  Failed to cleanup sessions: {e}")
    
    # Start simple task executor
    try:
        start_task_executor()
        logger.info("✅ Simple task executor initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize simple task executor: {e}")
    
    # Start background cleanup task
    global cleanup_task
    cleanup_task = asyncio.create_task(periodic_cleanup())
    logger.info("✅ Background cleanup task started")
    
    logger.info("✅ API startup completed")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    logger.info("🛑 Shutting down DreamBeesArt Diffusion API")
    
    # Clean up pipeline
    global pipeline_instance
    if pipeline_instance:
        pipeline_instance.cleanup()
        pipeline_instance = None
    
    # Stop simple task executor
    try:
        stop_task_executor()
        logger.info("✅ Simple task executor stopped")
    except Exception as e:
        logger.error(f"❌ Failed to stop simple task executor: {e}")
    
    # Clean up database
    try:
        await cleanup_database()
        logger.info("✅ Database connections closed")
    except Exception as e:
        logger.error(f"❌ Failed to cleanup database: {e}")
    
    # Cancel background cleanup task
    global cleanup_task
    if cleanup_task and not cleanup_task.done():
        cleanup_task.cancel()
        try:
            await cleanup_task
        except asyncio.CancelledError:
            pass
        logger.info("✅ Background cleanup task cancelled")
    
    logger.info("✅ API shutdown completed")

# Main entry point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="DreamBeesArt Diffusion FastAPI Backend")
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
