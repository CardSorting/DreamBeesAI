#!/usr/bin/env python3
"""
Waifu2x Processor for DreamFast Pipeline
=======================================

A Python wrapper for waifu2x image upscaling and denoising functionality.
Provides graceful fallback when waifu2x is not available or fails.
"""

import os
import subprocess
import logging
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from PIL import Image
import asyncio
import json

logger = logging.getLogger(__name__)

class Waifu2xProcessor:
    """Waifu2x processor with graceful fallback to normal processing."""
    
    def __init__(self, waifu2x_path: str = None, model_dir: str = None):
        """
        Initialize the Waifu2x processor.
        
        Args:
            waifu2x_path: Path to waifu2x.lua script (optional, auto-detects)
            model_dir: Path to waifu2x models directory (optional, auto-detects)
        """
        self.waifu2x_path = waifu2x_path or self._detect_waifu2x_path()
        self.model_dir = model_dir or self._detect_model_dir()
        self.is_available = self._check_availability()
        self.temp_dir = None
        
        if self.is_available:
            logger.info(f"✅ Waifu2x processor initialized successfully")
            logger.info(f"📁 Waifu2x script: {self.waifu2x_path}")
            logger.info(f"📦 Models directory: {self.model_dir}")
        else:
            logger.warning("⚠️  Waifu2x processor not available - will use fallback processing")
    
    def _detect_waifu2x_path(self) -> Optional[str]:
        """Auto-detect waifu2x.lua script path."""
        # Check if we're in the dreamfast directory
        current_dir = Path(__file__).parent
        waifu2x_script = current_dir / "waifu2x" / "waifu2x.lua"
        
        if waifu2x_script.exists():
            return str(waifu2x_script)
        
        # Check for lua in PATH
        try:
            result = subprocess.run(['which', 'lua'], capture_output=True, text=True)
            if result.returncode == 0:
                logger.info("✅ Lua found in PATH")
                return str(waifu2x_script) if waifu2x_script.exists() else None
        except FileNotFoundError:
            pass
        
        return None
    
    def _detect_model_dir(self) -> Optional[str]:
        """Auto-detect waifu2x models directory."""
        if self.waifu2x_path:
            waifu2x_dir = Path(self.waifu2x_path).parent
            models_dir = waifu2x_dir / "models" / "cunet" / "art"
            if models_dir.exists():
                return str(models_dir)
        return None
    
    def _check_availability(self) -> bool:
        """Check if waifu2x is available and properly configured."""
        if not self.waifu2x_path or not Path(self.waifu2x_path).exists():
            logger.warning("❌ Waifu2x script not found")
            return False
        
        if not self.model_dir or not Path(self.model_dir).exists():
            logger.warning("❌ Waifu2x models directory not found")
            return False
        
        # Check if lua is available
        try:
            result = subprocess.run(['lua', '--version'], capture_output=True, text=True)
            if result.returncode != 0:
                logger.warning("❌ Lua not available or not working")
                return False
        except FileNotFoundError:
            logger.warning("❌ Lua not found in PATH")
            return False
        
        # Check if required models exist
        required_models = [
            "scale2.0x_model.t7",
            "noise0_model.t7",
            "noise1_model.t7"
        ]
        
        for model in required_models:
            model_path = Path(self.model_dir) / model
            if not model_path.exists():
                logger.warning(f"❌ Required model not found: {model}")
                return False
        
        return True
    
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
        Process an image using waifu2x.
        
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
        if not self.is_available:
            logger.warning("⚠️  Waifu2x not available, returning original image")
            return input_image, {"method": "fallback", "reason": "waifu2x_not_available"}
        
        try:
            # Create temporary directory for processing
            self.temp_dir = tempfile.mkdtemp(prefix="waifu2x_")
            input_path = Path(self.temp_dir) / "input.png"
            output_path = Path(self.temp_dir) / "output.png"
            
            # Save input image
            input_image.save(input_path, "PNG")
            
            # Build waifu2x command
            cmd = [
                "lua",
                self.waifu2x_path,
                "-i", str(input_path),
                "-o", str(output_path),
                "-m", method,
                "-model_dir", self.model_dir,
                "-scale", str(scale),
                "-noise_level", str(noise_level),
                "-crop_size", "256",
                "-batch_size", "1",
                "-q", "1"  # Quiet mode
            ]
            
            if tta:
                cmd.extend(["-tta", "1", "-tta_level", "8"])
            
            # Run waifu2x
            logger.info(f"🎨 Running waifu2x with method: {method}, scale: {scale}, noise: {noise_level}")
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=Path(self.waifu2x_path).parent
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                logger.error(f"❌ Waifu2x processing timed out after {timeout}s")
                process.kill()
                await process.wait()
                return input_image, {"method": "fallback", "reason": "timeout"}
            
            if process.returncode != 0:
                logger.error(f"❌ Waifu2x failed with return code {process.returncode}")
                logger.error(f"stderr: {stderr.decode()}")
                return input_image, {"method": "fallback", "reason": "processing_failed"}
            
            # Check if output was created
            if not output_path.exists():
                logger.error("❌ Waifu2x did not produce output file")
                return input_image, {"method": "fallback", "reason": "no_output"}
            
            # Load processed image
            processed_image = Image.open(output_path)
            
            logger.info(f"✅ Waifu2x processing completed successfully")
            
            return processed_image, {
                "method": "waifu2x",
                "waifu2x_method": method,
                "noise_level": noise_level,
                "scale": scale,
                "style": style,
                "tta": tta,
                "processing_time": timeout  # Approximate
            }
            
        except Exception as e:
            logger.error(f"❌ Waifu2x processing failed: {e}")
            return input_image, {"method": "fallback", "reason": f"exception: {str(e)}"}
        
        finally:
            # Cleanup temporary files
            if self.temp_dir and Path(self.temp_dir).exists():
                shutil.rmtree(self.temp_dir)
                self.temp_dir = None
    
    async def upscale_image(
        self,
        input_image: Image.Image,
        scale: float = 2.0,
        style: str = "art",
        **kwargs
    ) -> Tuple[Optional[Image.Image], Dict[str, Any]]:
        """
        Upscale an image using waifu2x.
        
        Args:
            input_image: PIL Image to upscale
            scale: Scale factor (1.0-2.0)
            style: Style (art, photo)
            **kwargs: Additional arguments passed to process_image
        
        Returns:
            Tuple of (upscaled_image, metadata)
        """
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
        """
        Denoise an image using waifu2x.
        
        Args:
            input_image: PIL Image to denoise
            noise_level: Noise reduction level (0-3)
            style: Style (art, photo)
            **kwargs: Additional arguments passed to process_image
        
        Returns:
            Tuple of (denoised_image, metadata)
        """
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
        """
        Upscale and denoise an image using waifu2x.
        
        Args:
            input_image: PIL Image to process
            scale: Scale factor (1.0-2.0)
            noise_level: Noise reduction level (0-3)
            style: Style (art, photo)
            **kwargs: Additional arguments passed to process_image
        
        Returns:
            Tuple of (processed_image, metadata)
        """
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
            "waifu2x_path": self.waifu2x_path,
            "model_dir": self.model_dir,
            "models_available": self._check_models_available() if self.is_available else False
        }
    
    def _check_models_available(self) -> bool:
        """Check if required models are available."""
        if not self.model_dir:
            return False
        
        models_dir = Path(self.model_dir)
        required_models = [
            "scale2.0x_model.t7",
            "noise0_model.t7",
            "noise1_model.t7",
            "noise2_model.t7",
            "noise3_model.t7"
        ]
        
        return all((models_dir / model).exists() for model in required_models)
    
    def cleanup(self):
        """Clean up resources."""
        if self.temp_dir and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
            self.temp_dir = None
