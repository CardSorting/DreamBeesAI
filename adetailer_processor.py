#!/usr/bin/env python3
"""
External ADetailer Processor for Production Pipeline
===================================================

This module provides an external processor that integrates ADetailer functionality
into the production DreamFast pipeline for automatic face/detail enhancement.
"""

import logging
import time
import sys
import torch
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from PIL import Image
import gc

# Add adetailer_sdxl to Python path
sys.path.insert(0, str(Path(__file__).parent / "adetailer_sdxl"))

# Import adetailer components
try:
    from asdff.base import AdPipelineBase
    from asdff.yolo import yolo_detector
    from asdff.utils import ADOutput
    ADETAILER_AVAILABLE = True
except ImportError as e:
    logging.warning(f"ADetailer components not available: {e}")
    ADETAILER_AVAILABLE = False
    AdPipelineBase = None
    yolo_detector = None
    ADOutput = None

# Set up logging
logger = logging.getLogger(__name__)

class ADetailerProcessor:
    """
    External ADetailer processor for automatic face and detail enhancement.
    
    This processor can be integrated into any diffusion pipeline to automatically
    detect and enhance faces or other details in generated images.
    """
    
    def __init__(self, device: str = None, enable_inpainting: bool = True):
        """
        Initialize ADetailer processor.
        
        Args:
            device: Device to run on ('cuda' or 'cpu')
            enable_inpainting: Whether to enable inpainting functionality
        """
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.torch_device = torch.device(self.device)
        self.enable_inpainting = enable_inpainting and ADETAILER_AVAILABLE
        
        # ADetailer pipeline
        self.ad_pipeline = None
        self.is_initialized = False
        
        # Detection models
        self.detection_models = {
            "face": "face_yolov8n.pt",  # Default face detection
            "person": "person_yolov8n-seg.pt",  # Person detection with segmentation
            "hand": "hand_yolov8n.pt",  # Hand detection
            "mediapipe_face": "mediapipe_face_full.pt"  # MediaPipe face detection
        }
        
        # Performance stats
        self.stats = {
            "detection_time": 0,
            "inpainting_time": 0,
            "total_time": 0,
            "faces_detected": 0,
            "faces_enhanced": 0
        }
        
        if not ADETAILER_AVAILABLE:
            logger.warning("⚠️  ADetailer not available - processor will be disabled")
            self.enable_inpainting = False
        else:
            logger.info(f"✅ ADetailer processor initialized")
            logger.info(f"📱 Device: {self.device}")
            logger.info(f"🔧 Inpainting enabled: {self.enable_inpainting}")
    
    def initialize_with_pipeline(self, diffusion_pipeline) -> Dict[str, Any]:
        """
        Initialize ADetailer with components from a diffusion pipeline.
        
        Args:
            diffusion_pipeline: The main diffusion pipeline object
            
        Returns:
            Dict with initialization status and info
        """
        if not self.enable_inpainting:
            return {"status": "disabled", "reason": "adetailer_not_available"}
        
        if self.is_initialized:
            return {"status": "already_initialized"}
        
        start_time = time.time()
        
        try:
            logger.info("🔄 Initializing ADetailer with pipeline components...")
            
            # Initialize ADetailer pipeline with the diffusion pipeline
            self.ad_pipeline = AdPipelineBase(diffusion_pipeline.pipe)
            
            # Move to correct device if needed
            if hasattr(self.ad_pipeline, 'to'):
                self.ad_pipeline.to(self.torch_device)
            
            self.is_initialized = True
            init_time = time.time() - start_time
            
            logger.info(f"✅ ADetailer initialized successfully in {init_time:.3f}s")
            
            return {
                "status": "initialized",
                "initialization_time": init_time,
                "device": self.device,
                "available_models": list(self.detection_models.keys())
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize ADetailer: {e}")
            self.enable_inpainting = False
            return {
                "status": "failed",
                "error": str(e),
                "initialization_time": time.time() - start_time
            }
    
    async def process_image(
        self,
        image: Image.Image,
        prompt: str,
        negative_prompt: Optional[str] = None,
        detection_model: str = "face",
        confidence_threshold: float = 0.3,
        mask_dilation: int = 4,
        mask_blur: int = 4,
        mask_padding: int = 32,
        inpaint_strength: float = 0.4,
        inpaint_steps: int = 20,
        inpaint_cfg: float = 7.0,
        face_prompt: Optional[str] = None,
        face_negative_prompt: Optional[str] = None
    ) -> Tuple[Image.Image, Dict[str, Any]]:
        """
        Process an image with ADetailer for face/detail enhancement.
        
        Args:
            image: Input PIL Image
            prompt: Original prompt used for generation
            negative_prompt: Original negative prompt
            detection_model: Model to use for detection ('face', 'person', 'hand', 'mediapipe_face')
            confidence_threshold: Detection confidence threshold (0.0-1.0)
            mask_dilation: Mask dilation amount
            mask_blur: Mask blur amount
            mask_padding: Padding around detected areas
            inpaint_strength: Inpainting strength (0.0-1.0)
            inpaint_steps: Number of inpainting steps
            inpaint_cfg: CFG scale for inpainting
            face_prompt: Specific prompt for face enhancement (if None, uses original prompt)
            face_negative_prompt: Specific negative prompt for faces
            
        Returns:
            Tuple of (enhanced_image, processing_metadata)
        """
        if not self.enable_inpainting or not self.is_initialized:
            logger.info("⚠️  ADetailer not available - returning original image")
            return image, {
                "status": "disabled",
                "reason": "adetailer_not_initialized",
                "faces_detected": 0,
                "faces_enhanced": 0
            }
        
        start_time = time.time()
        
        try:
            logger.info(f"🔍 Processing image with ADetailer (model: {detection_model})")
            
            # Prepare detection model path
            model_name = self.detection_models.get(detection_model, "face_yolov8n.pt")
            
            # Prepare prompts for face enhancement
            final_prompt = face_prompt if face_prompt else prompt
            final_negative_prompt = face_negative_prompt if face_negative_prompt else negative_prompt
            
            # Detection phase
            detection_start = time.time()
            
            # Use custom detector with specified model
            def custom_detector(img):
                return yolo_detector(img, model_path=model_name, confidence=confidence_threshold)
            
            # Detection time
            self.stats["detection_time"] = time.time() - detection_start
            
            # Inpainting phase
            inpaint_start = time.time()
            
            # Prepare common parameters for all inpainting operations
            common_params = {
                "prompt": final_prompt,
                "negative_prompt": final_negative_prompt,
                "num_inference_steps": inpaint_steps,
                "guidance_scale": inpaint_cfg,
                "output_type": "pil"
            }
            
            # Inpainting-specific parameters
            inpaint_params = {
                "strength": inpaint_strength
            }
            
            # Process with ADetailer
            logger.info(f"🎨 Running ADetailer inpainting...")
            logger.info(f"   🎯 Prompt: {final_prompt}")
            logger.info(f"   ⚙️  Strength: {inpaint_strength}, Steps: {inpaint_steps}, CFG: {inpaint_cfg}")
            
            result = self.ad_pipeline(
                common=common_params,
                inpaint_only=inpaint_params,
                images=image,
                detectors=[custom_detector],
                mask_dilation=mask_dilation,
                mask_blur=mask_blur,
                mask_padding=mask_padding
            )
            
            self.stats["inpainting_time"] = time.time() - inpaint_start
            
            # Process results
            if result.images and len(result.images) > 0:
                enhanced_image = result.images[0]
                faces_detected = len(result.init_images) if result.init_images else 0
                faces_enhanced = len(result.images)
                
                logger.info(f"✅ ADetailer processing completed")
                logger.info(f"   🎯 Faces detected: {faces_detected}")
                logger.info(f"   ✨ Faces enhanced: {faces_enhanced}")
            else:
                # No faces detected or processing failed
                enhanced_image = image
                faces_detected = 0
                faces_enhanced = 0
                logger.info("ℹ️  No faces detected or processing failed - using original image")
            
            # Update stats
            self.stats["faces_detected"] = faces_detected
            self.stats["faces_enhanced"] = faces_enhanced
            self.stats["total_time"] = time.time() - start_time
            
            processing_metadata = {
                "status": "completed",
                "faces_detected": faces_detected,
                "faces_enhanced": faces_enhanced,
                "detection_time": self.stats["detection_time"],
                "inpainting_time": self.stats["inpainting_time"],
                "total_time": self.stats["total_time"],
                "detection_model": detection_model,
                "confidence_threshold": confidence_threshold,
                "parameters": {
                    "mask_dilation": mask_dilation,
                    "mask_blur": mask_blur,
                    "mask_padding": mask_padding,
                    "inpaint_strength": inpaint_strength,
                    "inpaint_steps": inpaint_steps,
                    "inpaint_cfg": inpaint_cfg,
                    "face_prompt": final_prompt,
                    "face_negative_prompt": final_negative_prompt
                }
            }
            
            logger.info(f"⏱️  ADetailer total time: {self.stats['total_time']:.3f}s")
            
            return enhanced_image, processing_metadata
            
        except Exception as e:
            logger.error(f"❌ ADetailer processing failed: {e}")
            processing_time = time.time() - start_time
            
            return image, {
                "status": "failed",
                "error": str(e),
                "processing_time": processing_time,
                "faces_detected": 0,
                "faces_enhanced": 0
            }
        finally:
            # Cleanup GPU memory
            if self.device == "cuda":
                torch.cuda.empty_cache()
            gc.collect()
    
    def get_available_models(self) -> List[str]:
        """Get list of available detection models."""
        return list(self.detection_models.keys())
    
    def cleanup(self):
        """Clean up resources."""
        logger.info("🧹 Cleaning up ADetailer resources...")
        
        if self.ad_pipeline:
            # Try to cleanup ADetailer pipeline
            if hasattr(self.ad_pipeline, 'cleanup'):
                self.ad_pipeline.cleanup()
            del self.ad_pipeline
            self.ad_pipeline = None
        
        if self.device == "cuda":
            torch.cuda.empty_cache()
        
        gc.collect()
        self.is_initialized = False
        logger.info("✅ ADetailer cleanup completed")

# Convenience function for standalone usage
async def enhance_image_with_adetailer(
    image: Image.Image,
    diffusion_pipeline,
    prompt: str,
    negative_prompt: Optional[str] = None,
    **kwargs
) -> Tuple[Image.Image, Dict[str, Any]]:
    """
    Standalone function to enhance an image with ADetailer.
    
    Args:
        image: Input PIL Image
        diffusion_pipeline: The main diffusion pipeline
        prompt: Original prompt
        negative_prompt: Original negative prompt
        **kwargs: Additional parameters for ADetailer processing
        
    Returns:
        Tuple of (enhanced_image, metadata)
    """
    processor = ADetailerProcessor()
    
    # Initialize with pipeline
    init_result = processor.initialize_with_pipeline(diffusion_pipeline)
    if init_result["status"] != "initialized":
        logger.warning(f"Failed to initialize ADetailer: {init_result}")
        return image, init_result
    
    try:
        # Process image
        enhanced_image, metadata = await processor.process_image(
            image, prompt, negative_prompt, **kwargs
        )
        return enhanced_image, metadata
    finally:
        # Cleanup
        processor.cleanup()

if __name__ == "__main__":
    # Test the processor
    print("ADetailer Processor Test")
    print(f"ADetailer available: {ADETAILER_AVAILABLE}")
    
    if ADETAILER_AVAILABLE:
        processor = ADetailerProcessor()
        print(f"Available models: {processor.get_available_models()}")
    else:
        print("ADetailer components not available for testing")
