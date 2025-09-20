#!/usr/bin/env python3
"""
Waifu2x Configuration for DreamFast Pipeline
============================================

Configuration settings for waifu2x integration with the production pipeline.
"""

from pathlib import Path
from typing import Dict, Any, Optional
import json
import logging

logger = logging.getLogger(__name__)

class Waifu2xConfig:
    """Configuration management for waifu2x integration."""
    
    DEFAULT_CONFIG = {
        "enabled": True,
        "waifu2x_path": None,  # Auto-detect
        "model_dir": None,     # Auto-detect
        "default_method": "noise_scale",
        "default_noise_level": 1,
        "default_scale": 2.0,
        "default_style": "art",
        "default_tta": False,
        "timeout": 120,
        "crop_size": 256,
        "batch_size": 1,
        "auto_fallback": True,
        "performance_limits": {
            "max_width": 2048,
            "max_height": 2048,
            "max_pixels": 4194304,  # 2048x2048
            "memory_limit_mb": 8192  # 8GB
        },
        "model_preferences": {
            "art": {
                "method": "noise_scale",
                "noise_level": 1,
                "scale": 2.0,
                "tta": False
            },
            "photo": {
                "method": "noise_scale",
                "noise_level": 2,
                "scale": 2.0,
                "tta": False
            }
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize waifu2x configuration.
        
        Args:
            config_path: Path to configuration file (optional)
        """
        self.config_path = Path(config_path) if config_path else None
        self.config = self.DEFAULT_CONFIG.copy()
        
        if self.config_path and self.config_path.exists():
            self.load_config()
        else:
            # Try to auto-detect paths
            self._auto_detect_paths()
    
    def load_config(self):
        """Load configuration from file."""
        if not self.config_path or not self.config_path.exists():
            logger.warning(f"Configuration file not found: {self.config_path}")
            return
        
        try:
            with open(self.config_path, 'r') as f:
                loaded_config = json.load(f)
            
            # Merge with defaults
            self.config.update(loaded_config)
            logger.info(f"✅ Loaded waifu2x configuration from {self.config_path}")
            
        except Exception as e:
            logger.error(f"❌ Failed to load configuration: {e}")
            logger.info("Using default configuration")
    
    def save_config(self):
        """Save current configuration to file."""
        if not self.config_path:
            logger.warning("No configuration path specified - cannot save")
            return
        
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            logger.info(f"✅ Saved waifu2x configuration to {self.config_path}")
            
        except Exception as e:
            logger.error(f"❌ Failed to save configuration: {e}")
    
    def _auto_detect_paths(self):
        """Auto-detect waifu2x paths."""
        current_dir = Path(__file__).parent
        
        # Check for waifu2x script
        waifu2x_script = current_dir / "waifu2x" / "waifu2x.lua"
        if waifu2x_script.exists():
            self.config["waifu2x_path"] = str(waifu2x_script)
            logger.info(f"🔍 Auto-detected waifu2x script: {waifu2x_script}")
        
        # Check for models directory
        models_dir = current_dir / "waifu2x" / "models" / "cunet" / "art"
        if models_dir.exists():
            self.config["model_dir"] = str(models_dir)
            logger.info(f"🔍 Auto-detected models directory: {models_dir}")
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a configuration setting."""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set_setting(self, key: str, value: Any):
        """Set a configuration setting."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def is_enabled(self) -> bool:
        """Check if waifu2x is enabled."""
        return self.get_setting("enabled", True)
    
    def get_waifu2x_path(self) -> Optional[str]:
        """Get waifu2x script path."""
        return self.get_setting("waifu2x_path")
    
    def get_model_dir(self) -> Optional[str]:
        """Get models directory path."""
        return self.get_setting("model_dir")
    
    def get_default_settings(self, style: str = "art") -> Dict[str, Any]:
        """Get default settings for a style."""
        style_prefs = self.get_setting(f"model_preferences.{style}", {})
        
        return {
            "method": style_prefs.get("method", self.get_setting("default_method", "noise_scale")),
            "noise_level": style_prefs.get("noise_level", self.get_setting("default_noise_level", 1)),
            "scale": style_prefs.get("scale", self.get_setting("default_scale", 2.0)),
            "tta": style_prefs.get("tta", self.get_setting("default_tta", False)),
            "timeout": self.get_setting("timeout", 120),
            "crop_size": self.get_setting("crop_size", 256),
            "batch_size": self.get_setting("batch_size", 1)
        }
    
    def should_apply_enhancement(self, width: int, height: int, memory_mb: float) -> bool:
        """Check if enhancement should be applied based on performance limits."""
        if not self.is_enabled():
            return False
        
        limits = self.get_setting("performance_limits", {})
        
        # Check dimensions
        max_width = limits.get("max_width", 2048)
        max_height = limits.get("max_height", 2048)
        
        if width > max_width or height > max_height:
            logger.warning(f"⚠️  Image too large for waifu2x: {width}x{height} (max: {max_width}x{max_height})")
            return False
        
        # Check pixel count
        max_pixels = limits.get("max_pixels", 4194304)
        if width * height > max_pixels:
            logger.warning(f"⚠️  Too many pixels for waifu2x: {width * height} (max: {max_pixels})")
            return False
        
        # Check memory
        memory_limit = limits.get("memory_limit_mb", 8192)
        if memory_mb > memory_limit:
            logger.warning(f"⚠️  Too much memory usage for waifu2x: {memory_mb:.1f}MB (max: {memory_limit}MB)")
            return False
        
        return True
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Get a summary of the current configuration."""
        return {
            "enabled": self.is_enabled(),
            "waifu2x_path": self.get_waifu2x_path(),
            "model_dir": self.get_model_dir(),
            "auto_fallback": self.get_setting("auto_fallback", True),
            "performance_limits": self.get_setting("performance_limits", {}),
            "default_settings": {
                "art": self.get_default_settings("art"),
                "photo": self.get_default_settings("photo")
            }
        }

# Global configuration instance
_config_instance = None

def get_waifu2x_config(config_path: Optional[str] = None) -> Waifu2xConfig:
    """Get global waifu2x configuration instance."""
    global _config_instance
    
    if _config_instance is None or config_path:
        _config_instance = Waifu2xConfig(config_path)
    
    return _config_instance

def create_default_config_file(config_path: str):
    """Create a default configuration file."""
    config = Waifu2xConfig()
    config.config_path = Path(config_path)
    config.save_config()
    logger.info(f"Created default configuration file: {config_path}")
