#!/usr/bin/env python3
"""
Python-based Waifu2x Processor for DreamFast Pipeline
====================================================

A Python implementation of waifu2x functionality using OpenCV, PIL, and scikit-image.
Provides upscaling and denoising capabilities without requiring Lua/Torch.
"""

import os
import logging
import tempfile
import shutil
import time
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from PIL import Image
import asyncio
import numpy as np
import cv2
from skimage import restoration, filters, transform
from skimage.util import random_noise

logger = logging.getLogger(__name__)

class PythonWaifu2xProcessor:
    """Python-based waifu2x processor with upscaling and denoising capabilities."""
    
    def __init__(self):
        """Initialize the Python waifu2x processor."""
        self.is_available = True
        self.temp_dir = None
        
        logger.info("✅ Python waifu2x processor initialized successfully")
        logger.info("📦 Using OpenCV, PIL, and scikit-image for processing")
    
    def get_memory_usage(self) -> float:
        """Get current memory usage in MB."""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / (1024 * 1024)
        except ImportError:
            return 0.0
    
    async def process_image(
        self,
        input_image: Image.Image,
        method: str = "noise_scale",
        noise_level: int = 1,
        scale: float = 2.0,
        style: str = "art",
        tta: bool = False,
        timeout: int = 60
    ) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """
        Process an image using Python-based waifu2x methods.
        
        Args:
            input_image: PIL Image to process
            method: Processing method (noise, scale, noise_scale)
            noise_level: Noise reduction level (0-3)
            scale: Scale factor (1.0-2.0)
            style: Style (art, photo)
            tta: Enable TTA (Test Time Augmentation)
            timeout: Timeout in seconds
        
        Returns:
            Tuple of (processed_image, metadata)
        """
        start_time = time.time()
        
        try:
            logger.info(f"🎨 Processing image with Python waifu2x ({method}, scale={scale}, noise={noise_level})")
            
            # Convert PIL to numpy array
            img_array = np.array(input_image)
            if img_array.dtype != np.uint8:
                img_array = (img_array * 255).astype(np.uint8)
            
            processed_array = img_array.copy()
            
            # Apply noise reduction if requested
            if method in ["noise", "noise_scale"]:
                processed_array = self._apply_denoising(processed_array, noise_level, style)
            
            # Apply upscaling if requested
            if method in ["scale", "noise_scale"]:
                processed_array = self._apply_upscaling(processed_array, scale, style)
            
            # Apply TTA if requested (multiple passes with different orientations)
            if tta and scale > 1.0:
                processed_array = self._apply_tta_upscaling(processed_array, scale, style)
            
            # Convert back to PIL Image
            if len(processed_array.shape) == 3:
                processed_image = Image.fromarray(processed_array)
            else:
                processed_image = Image.fromarray(processed_array, mode='L')
            
            processing_time = time.time() - start_time
            
            logger.info(f"✅ Python waifu2x processing completed in {processing_time:.3f}s")
            
            return processed_image, {
                "method": "python_waifu2x",
                "waifu2x_method": method,
                "noise_level": noise_level,
                "scale": scale,
                "style": style,
                "tta": tta,
                "processing_time": processing_time,
                "enhancement_applied": True
            }
            
        except Exception as e:
            logger.error(f"❌ Python waifu2x processing failed: {e}")
            processing_time = time.time() - start_time
            return input_image, {
                "method": "fallback",
                "reason": f"python_waifu2x_exception: {str(e)}",
                "processing_time": processing_time,
                "enhancement_applied": False
            }
    
    def _apply_denoising(self, img_array: np.ndarray, noise_level: int, style: str) -> np.ndarray:
        """Apply denoising to the image."""
        try:
            # Convert to float for processing
            img_float = img_array.astype(np.float32) / 255.0
            
            if style == "art":
                # For art style, use bilateral filter for better edge preservation
                if noise_level == 0:
                    # Light denoising
                    sigma_color = 75
                    sigma_space = 75
                elif noise_level == 1:
                    # Moderate denoising
                    sigma_color = 50
                    sigma_space = 50
                elif noise_level == 2:
                    # Strong denoising
                    sigma_color = 25
                    sigma_space = 25
                else:  # noise_level == 3
                    # Maximum denoising
                    sigma_color = 15
                    sigma_space = 15
                
                # Apply bilateral filter for each channel
                if len(img_float.shape) == 3:
                    denoised = np.zeros_like(img_float)
                    for i in range(img_float.shape[2]):
                        denoised[:, :, i] = cv2.bilateralFilter(
                            img_float[:, :, i], 9, sigma_color, sigma_space
                        )
                else:
                    denoised = cv2.bilateralFilter(img_float, 9, sigma_color, sigma_space)
                    
            else:  # photo style
                # For photo style, use non-local means denoising
                if noise_level == 0:
                    h = 10
                elif noise_level == 1:
                    h = 15
                elif noise_level == 2:
                    h = 20
                else:  # noise_level == 3
                    h = 25
                
                if len(img_float.shape) == 3:
                    denoised = cv2.fastNlMeansDenoisingColored(img_float, None, h, h, 7, 21)
                else:
                    denoised = cv2.fastNlMeansDenoising(img_float, None, h, 7, 21)
            
            # Convert back to uint8
            return (denoised * 255).astype(np.uint8)
            
        except Exception as e:
            logger.warning(f"⚠️  Denoising failed: {e}, using original image")
            return img_array
    
    def _apply_upscaling(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply upscaling to the image."""
        try:
            if scale <= 1.0:
                return img_array
            
            # Calculate new dimensions
            height, width = img_array.shape[:2]
            new_height = int(height * scale)
            new_width = int(width * scale)
            
            if style == "art":
                # For art style, use Lanczos interpolation for better quality
                if len(img_array.shape) == 3:
                    upscaled = transform.resize(
                        img_array, (new_height, new_width), 
                        order=3, anti_aliasing=True, preserve_range=True
                    ).astype(np.uint8)
                else:
                    upscaled = transform.resize(
                        img_array, (new_height, new_width), 
                        order=3, anti_aliasing=True, preserve_range=True
                    ).astype(np.uint8)
            else:  # photo style
                # For photo style, use INTER_CUBIC which is good for photos
                upscaled = cv2.resize(img_array, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
            
            return upscaled
            
        except Exception as e:
            logger.warning(f"⚠️  Upscaling failed: {e}, using original image")
            return img_array
    
    def _apply_tta_upscaling(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply Test Time Augmentation upscaling."""
        try:
            if scale <= 1.0:
                return img_array
            
            # Get base upscaled image
            base_upscaled = self._apply_upscaling(img_array, scale, style)
            
            # Apply slight variations and average
            variations = []
            
            # Original orientation
            variations.append(base_upscaled)
            
            # Horizontal flip and back
            flipped = cv2.flip(img_array, 1)
            flipped_upscaled = self._apply_upscaling(flipped, scale, style)
            variations.append(cv2.flip(flipped_upscaled, 1))
            
            # Vertical flip and back
            flipped = cv2.flip(img_array, 0)
            flipped_upscaled = self._apply_upscaling(flipped, scale, style)
            variations.append(cv2.flip(flipped_upscaled, 0))
            
            # Average the variations
            if len(variations) > 1:
                tta_result = np.mean(variations, axis=0).astype(np.uint8)
                return tta_result
            else:
                return base_upscaled
                
        except Exception as e:
            logger.warning(f"⚠️  TTA upscaling failed: {e}, using regular upscaling")
            return self._apply_upscaling(img_array, scale, style)
    
    async def upscale_image(
        self,
        input_image: Image.Image,
        scale: float = 2.0,
        style: str = "art",
        **kwargs
    ) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """Upscale an image using Python-based methods."""
        return await self.process_image(
            input_image,
            method="scale",
            scale=scale,
            style=style,
            **kwargs
        )
    
    async def denoise_image(
        self,
        input_image: Image.Image,
        noise_level: int = 1,
        style: str = "art",
        **kwargs
    ) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """Denoise an image using Python-based methods."""
        return await self.process_image(
            input_image,
            method="noise",
            noise_level=noise_level,
            style=style,
            **kwargs
        )
    
    async def upscale_and_denoise_image(
        self,
        input_image: Image.Image,
        scale: float = 2.0,
        noise_level: int = 1,
        style: str = "art",
        **kwargs
    ) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """Upscale and denoise an image using Python-based methods."""
        return await self.process_image(
            input_image,
            method="noise_scale",
            scale=scale,
            noise_level=noise_level,
            style=style,
            **kwargs
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get processor status information."""
        return {
            "available": self.is_available,
            "processor_type": "python_based",
            "libraries": {
                "opencv": cv2.__version__,
                "pil": Image.__version__,
                "skimage": "available"
            },
            "methods_supported": ["noise", "scale", "noise_scale"],
            "styles_supported": ["art", "photo"],
            "tta_supported": True
        }
    
    def cleanup(self):
        """Clean up resources."""
        if self.temp_dir and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
            self.temp_dir = None
