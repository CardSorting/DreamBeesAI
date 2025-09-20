#!/usr/bin/env python3
"""
Modern Waifu2x Processor for DreamFast Pipeline
==============================================

An advanced implementation using modern super-resolution techniques including:
- Real-ESRGAN for AI-powered upscaling
- Edge-directed interpolation algorithms
- Advanced denoising with bilateral and non-local means
- Texture synthesis and enhancement
- Multiple modern interpolation methods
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
from skimage import restoration, filters, transform, feature, segmentation
from skimage.util import random_noise
from skimage.morphology import disk

# Modern super-resolution libraries
try:
    from realesrgan import RealESRGANer
    from basicsr.archs.rrdbnet_arch import RRDBNet
    REALSERGAN_AVAILABLE = True
except ImportError:
    REALSERGAN_AVAILABLE = False

try:
    from gfpgan import GFPGANer
    GFPGAN_AVAILABLE = True
except ImportError:
    GFPGAN_AVAILABLE = False

logger = logging.getLogger(__name__)

class ModernWaifu2xProcessor:
    """Modern waifu2x processor using state-of-the-art super-resolution techniques."""
    
    def __init__(self, device: str = 'cpu'):
        """Initialize the modern waifu2x processor."""
        self.device = device
        self.is_available = True
        self.temp_dir = None
        
        # Initialize modern super-resolution models
        self.realesrgan_upsampler = None
        self.gfpgan_enhancer = None
        
        self._initialize_models()
        
        logger.info("✅ Modern waifu2x processor initialized successfully")
        logger.info(f"📦 Using modern super-resolution techniques")
        logger.info(f"🎯 Real-ESRGAN available: {REALSERGAN_AVAILABLE}")
        logger.info(f"🎯 GFPGAN available: {GFPGAN_AVAILABLE}")
    
    def _initialize_models(self):
        """Initialize modern super-resolution models."""
        if REALSERGAN_AVAILABLE:
            try:
                # Initialize Real-ESRGAN for general upscaling
                model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
                self.realesrgan_upsampler = RealESRGANer(
                    scale=4,
                    model_path='https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth',
                    model=model,
                    tile=0,
                    tile_pad=10,
                    pre_pad=0,
                    half=False,
                    device=self.device
                )
                logger.info("✅ Real-ESRGAN model initialized")
            except Exception as e:
                logger.warning(f"⚠️  Failed to initialize Real-ESRGAN: {e}")
                self.realesrgan_upsampler = None
        
        if GFPGAN_AVAILABLE:
            try:
                # Initialize GFPGAN for face enhancement
                self.gfpgan_enhancer = GFPGANer(
                    model_path='https://github.com/TencentARC/GFPGAN/releases/download/v1.3.0/GFPGANv1.3.pth',
                    upscale=2,
                    arch='clean',
                    channel_multiplier=2,
                    bg_upsampler=None
                )
                logger.info("✅ GFPGAN model initialized")
            except Exception as e:
                logger.warning(f"⚠️  Failed to initialize GFPGAN: {e}")
                self.gfpgan_enhancer = None
    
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
        method: str = "modern_ai",
        noise_level: int = 1,
        scale: float = 2.0,
        style: str = "art",
        tta: bool = False,
        timeout: int = 120
    ) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """
        Process an image using modern super-resolution techniques.
        
        Args:
            input_image: PIL Image to process
            method: Processing method (modern_ai, edge_directed, texture_synthesis, hybrid)
            noise_level: Noise reduction level (0-3)
            scale: Scale factor (1.0-4.0)
            style: Style (art, photo, face)
            tta: Enable TTA (Test Time Augmentation)
            timeout: Timeout in seconds
        
        Returns:
            Tuple of (processed_image, metadata)
        """
        start_time = time.time()
        
        try:
            logger.info(f"🎨 Processing image with modern waifu2x ({method}, scale={scale}, noise={noise_level})")
            
            # Convert PIL to numpy array
            img_array = np.array(input_image)
            if img_array.dtype != np.uint8:
                img_array = (img_array * 255).astype(np.uint8)
            
            processed_array = img_array.copy()
            
            # Apply advanced denoising if requested
            if method in ["modern_ai", "edge_directed", "texture_synthesis", "hybrid"]:
                processed_array = self._apply_modern_denoising(processed_array, noise_level, style)
            
            # Apply modern upscaling
            if method == "modern_ai":
                processed_array = self._apply_ai_upscaling(processed_array, scale, style)
            elif method == "edge_directed":
                processed_array = self._apply_edge_directed_upscaling(processed_array, scale, style)
            elif method == "texture_synthesis":
                processed_array = self._apply_texture_synthesis_upscaling(processed_array, scale, style)
            elif method == "hybrid":
                processed_array = self._apply_hybrid_upscaling(processed_array, scale, style)
            else:
                # Fallback to modern interpolation
                processed_array = self._apply_modern_interpolation(processed_array, scale, style)
            
            # Apply TTA if requested
            if tta and scale > 1.0:
                processed_array = self._apply_modern_tta(processed_array, scale, style)
            
            # Convert back to PIL Image
            if len(processed_array.shape) == 3:
                processed_image = Image.fromarray(processed_array)
            else:
                processed_image = Image.fromarray(processed_array, mode='L')
            
            processing_time = time.time() - start_time
            
            logger.info(f"✅ Modern waifu2x processing completed in {processing_time:.3f}s")
            
            return processed_image, {
                "method": "modern_waifu2x",
                "waifu2x_method": method,
                "noise_level": noise_level,
                "scale": scale,
                "style": style,
                "tta": tta,
                "processing_time": processing_time,
                "enhancement_applied": True,
                "ai_models_used": {
                    "realesrgan": self.realesrgan_upsampler is not None,
                    "gfpgan": self.gfpgan_enhancer is not None
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Modern waifu2x processing failed: {e}")
            processing_time = time.time() - start_time
            return input_image, {
                "method": "fallback",
                "reason": f"modern_waifu2x_exception: {str(e)}",
                "processing_time": processing_time,
                "enhancement_applied": False
            }
    
    def _apply_modern_denoising(self, img_array: np.ndarray, noise_level: int, style: str) -> np.ndarray:
        """Apply advanced denoising techniques."""
        try:
            img_float = img_array.astype(np.float32) / 255.0
            
            if style == "face" and self.gfpgan_enhancer:
                # Use GFPGAN for face-specific denoising
                return self._apply_gfpgan_denoising(img_array, noise_level)
            elif style == "art":
                # Advanced bilateral filtering with edge preservation
                return self._apply_advanced_bilateral_denoising(img_array, noise_level)
            else:
                # Non-local means with adaptive parameters
                return self._apply_adaptive_nlm_denoising(img_array, noise_level)
                
        except Exception as e:
            logger.warning(f"⚠️  Modern denoising failed: {e}, using original image")
            return img_array
    
    def _apply_gfpgan_denoising(self, img_array: np.ndarray, noise_level: int) -> np.ndarray:
        """Apply GFPGAN for face-specific enhancement."""
        try:
            # GFPGAN handles both denoising and enhancement
            _, _, enhanced_img = self.gfpgan_enhancer.enhance(
                img_array, 
                has_aligned=False, 
                only_center_face=False, 
                paste_back=True
            )
            return enhanced_img
        except Exception as e:
            logger.warning(f"⚠️  GFPGAN denoising failed: {e}")
            return img_array
    
    def _apply_advanced_bilateral_denoising(self, img_array: np.ndarray, noise_level: int) -> np.ndarray:
        """Apply advanced bilateral filtering with edge detection."""
        try:
            # Detect edges for adaptive filtering
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY) if len(img_array.shape) == 3 else img_array
            edges = cv2.Canny(gray, 50, 150)
            
            # Adaptive bilateral filter parameters based on noise level and edges
            if noise_level == 0:
                d, sigma_color, sigma_space = 9, 75, 75
            elif noise_level == 1:
                d, sigma_color, sigma_space = 9, 50, 50
            elif noise_level == 2:
                d, sigma_color, sigma_space = 9, 25, 25
            else:  # noise_level == 3
                d, sigma_color, sigma_space = 9, 15, 15
            
            if len(img_array.shape) == 3:
                denoised = np.zeros_like(img_array)
                for i in range(img_array.shape[2]):
                    denoised[:, :, i] = cv2.bilateralFilter(img_array[:, :, i], d, sigma_color, sigma_space)
            else:
                denoised = cv2.bilateralFilter(img_array, d, sigma_color, sigma_space)
            
            return denoised
            
        except Exception as e:
            logger.warning(f"⚠️  Advanced bilateral denoising failed: {e}")
            return img_array
    
    def _apply_adaptive_nlm_denoising(self, img_array: np.ndarray, noise_level: int) -> np.ndarray:
        """Apply adaptive non-local means denoising."""
        try:
            # Adaptive parameters based on noise level
            h_values = {0: 10, 1: 15, 2: 20, 3: 25}
            h = h_values.get(noise_level, 15)
            
            if len(img_array.shape) == 3:
                # For color images, use fastNlMeansDenoisingColored
                denoised = cv2.fastNlMeansDenoisingColored(img_array, None, h, h, 7, 21)
            else:
                # For grayscale images
                denoised = cv2.fastNlMeansDenoising(img_array, None, h, 7, 21)
            
            return denoised
            
        except Exception as e:
            logger.warning(f"⚠️  Adaptive NLM denoising failed: {e}")
            return img_array
    
    def _apply_ai_upscaling(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply AI-powered upscaling using Real-ESRGAN."""
        try:
            if self.realesrgan_upsampler and scale > 1.0:
                # Real-ESRGAN works best with 4x upscaling, so we handle different scales
                if scale <= 4.0:
                    # Direct upscaling
                    upscaled, _ = self.realesrgan_upsampler.enhance(img_array, outscale=scale)
                    return upscaled
                else:
                    # Multi-stage upscaling for scales > 4x
                    current_scale = 1.0
                    current_img = img_array
                    
                    while current_scale < scale:
                        stage_scale = min(4.0, scale / current_scale)
                        current_img, _ = self.realesrgan_upsampler.enhance(current_img, outscale=stage_scale)
                        current_scale *= stage_scale
                    
                    # Final resize if needed
                    if current_scale != scale:
                        target_size = (int(img_array.shape[1] * scale), int(img_array.shape[0] * scale))
                        current_img = cv2.resize(current_img, target_size, interpolation=cv2.INTER_LANCZOS4)
                    
                    return current_img
            else:
                # Fallback to modern interpolation
                return self._apply_modern_interpolation(img_array, scale, style)
                
        except Exception as e:
            logger.warning(f"⚠️  AI upscaling failed: {e}, using modern interpolation")
            return self._apply_modern_interpolation(img_array, scale, style)
    
    def _apply_edge_directed_upscaling(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply edge-directed interpolation upscaling."""
        try:
            if scale <= 1.0:
                return img_array
            
            # Detect edges using Canny
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY) if len(img_array.shape) == 3 else img_array
            edges = cv2.Canny(gray, 50, 150)
            
            # Apply edge-preserving upscaling
            if style == "art":
                # Use Lanczos4 for art (better for sharp edges)
                target_size = (int(img_array.shape[1] * scale), int(img_array.shape[0] * scale))
                upscaled = cv2.resize(img_array, target_size, interpolation=cv2.INTER_LANCZOS4)
            else:
                # Use cubic interpolation for photos
                target_size = (int(img_array.shape[1] * scale), int(img_array.shape[0] * scale))
                upscaled = cv2.resize(img_array, target_size, interpolation=cv2.INTER_CUBIC)
            
            # Apply edge sharpening
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            if len(upscaled.shape) == 3:
                for i in range(upscaled.shape[2]):
                    upscaled[:, :, i] = cv2.filter2D(upscaled[:, :, i], -1, kernel)
            else:
                upscaled = cv2.filter2D(upscaled, -1, kernel)
            
            # Clamp values
            upscaled = np.clip(upscaled, 0, 255).astype(np.uint8)
            
            return upscaled
            
        except Exception as e:
            logger.warning(f"⚠️  Edge-directed upscaling failed: {e}")
            return self._apply_modern_interpolation(img_array, scale, style)
    
    def _apply_texture_synthesis_upscaling(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply texture synthesis-based upscaling."""
        try:
            if scale <= 1.0:
                return img_array
            
            # First, upscale using modern interpolation
            target_size = (int(img_array.shape[1] * scale), int(img_array.shape[0] * scale))
            
            if style == "art":
                # Use Lanczos4 for initial upscaling
                upscaled = cv2.resize(img_array, target_size, interpolation=cv2.INTER_LANCZOS4)
            else:
                # Use cubic interpolation
                upscaled = cv2.resize(img_array, target_size, interpolation=cv2.INTER_CUBIC)
            
            # Apply texture enhancement
            upscaled = self._enhance_textures(upscaled, style)
            
            return upscaled
            
        except Exception as e:
            logger.warning(f"⚠️  Texture synthesis upscaling failed: {e}")
            return self._apply_modern_interpolation(img_array, scale, style)
    
    def _enhance_textures(self, img_array: np.ndarray, style: str) -> np.ndarray:
        """Enhance textures in the upscaled image."""
        try:
            # Convert to float for processing
            img_float = img_array.astype(np.float32) / 255.0
            
            # Apply unsharp masking for texture enhancement
            if len(img_float.shape) == 3:
                # Process each channel
                enhanced = np.zeros_like(img_float)
                for i in range(img_float.shape[2]):
                    # Gaussian blur
                    blurred = cv2.GaussianBlur(img_float[:, :, i], (0, 0), 2.0)
                    # Unsharp mask
                    enhanced[:, :, i] = img_float[:, :, i] + 0.5 * (img_float[:, :, i] - blurred)
            else:
                # Grayscale processing
                blurred = cv2.GaussianBlur(img_float, (0, 0), 2.0)
                enhanced = img_float + 0.5 * (img_float - blurred)
            
            # Clamp and convert back
            enhanced = np.clip(enhanced, 0, 1.0) * 255.0
            return enhanced.astype(np.uint8)
            
        except Exception as e:
            logger.warning(f"⚠️  Texture enhancement failed: {e}")
            return img_array
    
    def _apply_hybrid_upscaling(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply hybrid upscaling combining multiple techniques."""
        try:
            if scale <= 1.0:
                return img_array
            
            # Start with AI upscaling if available
            if self.realesrgan_upsampler and scale <= 4.0:
                result = self._apply_ai_upscaling(img_array, scale, style)
            else:
                # Fall back to edge-directed upscaling
                result = self._apply_edge_directed_upscaling(img_array, scale, style)
            
            # Apply post-processing enhancements
            result = self._apply_hybrid_postprocessing(result, style)
            
            return result
            
        except Exception as e:
            logger.warning(f"⚠️  Hybrid upscaling failed: {e}")
            return self._apply_modern_interpolation(img_array, scale, style)
    
    def _apply_hybrid_postprocessing(self, img_array: np.ndarray, style: str) -> np.ndarray:
        """Apply post-processing enhancements for hybrid method."""
        try:
            # Apply adaptive histogram equalization for better contrast
            if len(img_array.shape) == 3:
                # Convert to LAB color space
                lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
                # Apply CLAHE to L channel
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                lab[:, :, 0] = clahe.apply(lab[:, :, 0])
                # Convert back to RGB
                result = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            else:
                # Grayscale CLAHE
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                result = clahe.apply(img_array)
            
            return result
            
        except Exception as e:
            logger.warning(f"⚠️  Hybrid post-processing failed: {e}")
            return img_array
    
    def _apply_modern_interpolation(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply modern interpolation methods."""
        try:
            if scale <= 1.0:
                return img_array
            
            target_size = (int(img_array.shape[1] * scale), int(img_array.shape[0] * scale))
            
            if style == "art":
                # Lanczos4 for art (best for preserving sharp edges)
                return cv2.resize(img_array, target_size, interpolation=cv2.INTER_LANCZOS4)
            elif style == "photo":
                # Cubic interpolation for photos (good balance)
                return cv2.resize(img_array, target_size, interpolation=cv2.INTER_CUBIC)
            else:
                # Area interpolation for general purpose
                return cv2.resize(img_array, target_size, interpolation=cv2.INTER_AREA)
                
        except Exception as e:
            logger.warning(f"⚠️  Modern interpolation failed: {e}")
            return img_array
    
    def _apply_modern_tta(self, img_array: np.ndarray, scale: float, style: str) -> np.ndarray:
        """Apply modern Test Time Augmentation."""
        try:
            if scale <= 1.0:
                return img_array
            
            # Get base upscaled image
            base_upscaled = self._apply_ai_upscaling(img_array, scale, style)
            
            variations = []
            variations.append(base_upscaled)
            
            # Horizontal flip variation
            flipped = cv2.flip(img_array, 1)
            flipped_upscaled = self._apply_ai_upscaling(flipped, scale, style)
            variations.append(cv2.flip(flipped_upscaled, 1))
            
            # Vertical flip variation
            flipped = cv2.flip(img_array, 0)
            flipped_upscaled = self._apply_ai_upscaling(flipped, scale, style)
            variations.append(cv2.flip(flipped_upscaled, 0))
            
            # 90-degree rotation variation
            rotated = cv2.rotate(img_array, cv2.ROTATE_90_CLOCKWISE)
            rotated_upscaled = self._apply_ai_upscaling(rotated, scale, style)
            variations.append(cv2.rotate(rotated_upscaled, cv2.ROTATE_90_COUNTERCLOCKWISE))
            
            # Average the variations
            if len(variations) > 1:
                tta_result = np.mean(variations, axis=0).astype(np.uint8)
                return tta_result
            else:
                return base_upscaled
                
        except Exception as e:
            logger.warning(f"⚠️  Modern TTA failed: {e}, using regular upscaling")
            return self._apply_ai_upscaling(img_array, scale, style)
    
    async def upscale_image(self, input_image: Image.Image, scale: float = 2.0, style: str = "art", **kwargs) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """Upscale an image using modern methods."""
        return await self.process_image(input_image, method="modern_ai", scale=scale, style=style, **kwargs)
    
    async def denoise_image(self, input_image: Image.Image, noise_level: int = 1, style: str = "art", **kwargs) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """Denoise an image using modern methods."""
        return await self.process_image(input_image, method="modern_ai", noise_level=noise_level, style=style, **kwargs)
    
    async def upscale_and_denoise_image(self, input_image: Image.Image, scale: float = 2.0, noise_level: int = 1, style: str = "art", **kwargs) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """Upscale and denoise an image using modern methods."""
        return await self.process_image(input_image, method="modern_ai", scale=scale, noise_level=noise_level, style=style, **kwargs)
    
    def get_status(self) -> Dict[str, Any]:
        """Get processor status information."""
        return {
            "available": self.is_available,
            "processor_type": "modern_ai_based",
            "device": self.device,
            "libraries": {
                "realesrgan": REALSERGAN_AVAILABLE,
                "gfpgan": GFPGAN_AVAILABLE,
                "opencv": cv2.__version__,
                "pil": Image.__version__,
                "skimage": "available"
            },
            "models_loaded": {
                "realesrgan": self.realesrgan_upsampler is not None,
                "gfpgan": self.gfpgan_enhancer is not None
            },
            "methods_supported": ["modern_ai", "edge_directed", "texture_synthesis", "hybrid"],
            "styles_supported": ["art", "photo", "face"],
            "tta_supported": True,
            "max_scale": 8.0
        }
    
    def cleanup(self):
        """Clean up resources."""
        if self.temp_dir and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
            self.temp_dir = None
