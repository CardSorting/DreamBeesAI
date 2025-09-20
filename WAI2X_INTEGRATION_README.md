# Waifu2x Integration for DreamFast Pipeline

This document describes the integration of waifu2x image upscaling and denoising capabilities into the DreamFast production pipeline.

## Overview

The waifu2x integration provides:
- **Automatic image enhancement** after Stable Diffusion generation
- **Graceful fallback** when waifu2x is not available
- **Configurable processing options** for different use cases
- **Performance limits** to prevent resource exhaustion
- **Multiple processing methods** (noise reduction, upscaling, combined)

## Files Added

### Core Integration Files
- `waifu2x_processor.py` - Main waifu2x processor class
- `waifu2x_config.py` - Configuration management system
- `test_waifu2x_integration.py` - Integration test script

### Modified Files
- `production_pipeline.py` - Enhanced with waifu2x integration

## Installation Requirements

### System Requirements
- **Lua** - Required for running waifu2x scripts
- **Torch/LuaJIT** - Required for waifu2x models
- **CUDA** (optional) - For GPU acceleration

### Python Dependencies
All required dependencies are already included in the existing `requirements.txt`.

## Quick Start

### 1. Basic Usage

```python
from production_pipeline import ProductionDiffusionPipeline

# Initialize pipeline with waifu2x enabled (default)
pipeline = ProductionDiffusionPipeline(enable_waifu2x=True)

# Generate image with waifu2x enhancement
result = await pipeline.generate_image(
    prompt="a beautiful landscape",
    enable_waifu2x=True,
    waifu2x_method="noise_scale",
    waifu2x_scale=2.0,
    waifu2x_noise_level=1,
    waifu2x_style="art"
)

# Check enhancement results
if result['waifu2x_enhancement']['enhancement_applied']:
    print("Waifu2x enhancement applied successfully!")
else:
    print(f"Waifu2x failed: {result['waifu2x_enhancement']['reason']}")
```

### 2. Command Line Usage

```bash
# Generate with waifu2x enhancement
python production_pipeline.py \
    --prompt "a beautiful landscape" \
    --output enhanced_image.png \
    --enable-waifu2x \
    --waifu2x-method noise_scale \
    --waifu2x-scale 2.0 \
    --waifu2x-noise-level 1 \
    --waifu2x-style art

# Generate without waifu2x enhancement
python production_pipeline.py \
    --prompt "a beautiful landscape" \
    --output normal_image.png \
    --disable-waifu2x
```

## Configuration

### Automatic Configuration
The system automatically detects:
- Waifu2x script path (`./waifu2x/waifu2x.lua`)
- Models directory (`./waifu2x/models/cunet/art`)
- Available models and capabilities

### Manual Configuration
Create a configuration file for custom settings:

```python
from waifu2x_config import create_default_config_file

# Create default config file
create_default_config_file("waifu2x_config.json")

# Load custom configuration
from waifu2x_config import get_waifu2x_config
config = get_waifu2x_config("custom_config.json")
```

### Configuration Options

```json
{
  "enabled": true,
  "default_method": "noise_scale",
  "default_noise_level": 1,
  "default_scale": 2.0,
  "default_style": "art",
  "default_tta": false,
  "timeout": 120,
  "performance_limits": {
    "max_width": 2048,
    "max_height": 2048,
    "max_pixels": 4194304,
    "memory_limit_mb": 8192
  },
  "model_preferences": {
    "art": {
      "method": "noise_scale",
      "noise_level": 1,
      "scale": 2.0,
      "tta": false
    },
    "photo": {
      "method": "noise_scale",
      "noise_level": 2,
      "scale": 2.0,
      "tta": false
    }
  }
}
```

## Processing Methods

### Available Methods
- **`noise`** - Noise reduction only
- **`scale`** - Upscaling only  
- **`noise_scale`** - Combined noise reduction and upscaling (recommended)

### Style Options
- **`art`** - Optimized for artwork/anime style images
- **`photo`** - Optimized for photographic images

### Noise Levels
- **0** - Light noise reduction
- **1** - Moderate noise reduction (default)
- **2** - Strong noise reduction
- **3** - Maximum noise reduction

### Scale Factors
- **1.0** - No upscaling (noise reduction only)
- **2.0** - 2x upscaling (default)
- Custom values between 1.0 and 2.0 supported

## Graceful Fallback

The integration includes comprehensive fallback mechanisms:

### Automatic Fallback Triggers
1. **Waifu2x not available** - Lua not installed or waifu2x scripts missing
2. **Models not found** - Required waifu2x models missing
3. **Processing timeout** - Waifu2x processing takes too long
4. **Processing failure** - Waifu2x returns error or no output
5. **Resource limits exceeded** - Image too large or memory usage too high

### Fallback Behavior
- Original image is returned unchanged
- Detailed error information is logged
- Processing continues normally
- No pipeline interruption

## Performance Considerations

### Automatic Limits
The system automatically prevents processing when:
- Image dimensions exceed 2048x2048
- Total pixels exceed 4,194,304 (2048²)
- Memory usage exceeds 8GB

### Optimization Tips
1. **Use appropriate noise levels** - Higher levels take longer
2. **Enable TTA sparingly** - TTA significantly increases processing time
3. **Monitor memory usage** - Large images require more memory
4. **Consider batch processing** - Process multiple images efficiently

## Testing

Run the integration tests:

```bash
python test_waifu2x_integration.py
```

The test script will:
1. Test configuration system
2. Test waifu2x processor (if available)
3. Test pipeline integration
4. Provide detailed results and recommendations

## Troubleshooting

### Common Issues

#### Waifu2x Not Available
```
⚠️ Waifu2x processor not available - will use fallback processing
```
**Solution**: Install Lua and ensure waifu2x scripts are in the correct location.

#### Models Not Found
```
❌ Required model not found: scale2.0x_model.t7
```
**Solution**: Ensure waifu2x models are downloaded and in the correct directory.

#### Processing Timeout
```
❌ Waifu2x processing timed out after 120s
```
**Solution**: Increase timeout in configuration or reduce image size.

#### Memory Issues
```
⚠️ Too much memory usage for waifu2x: 10240.0MB (max: 8192MB)
```
**Solution**: Reduce image size or increase memory limits in configuration.

### Debug Mode
Enable debug logging for detailed troubleshooting:

```python
import logging
logging.getLogger().setLevel(logging.DEBUG)
```

## API Reference

### ProductionDiffusionPipeline

#### New Parameters
- `enable_waifu2x: bool = True` - Enable/disable waifu2x enhancement
- `waifu2x_method: str = "noise_scale"` - Processing method
- `waifu2x_noise_level: int = 1` - Noise reduction level (0-3)
- `waifu2x_scale: float = 2.0` - Scale factor
- `waifu2x_style: str = "art"` - Style (art/photo)
- `waifu2x_tta: bool = False` - Enable TTA

#### Enhanced Return Values
- `waifu2x_time` - Processing time for waifu2x enhancement
- `waifu2x_enhancement` - Detailed enhancement metadata
- Enhanced `parameters` dict with waifu2x settings

### Waifu2xProcessor

#### Main Methods
- `process_image()` - Process image with specified method
- `upscale_image()` - Upscale image only
- `denoise_image()` - Denoise image only
- `upscale_and_denoise_image()` - Combined processing

#### Utility Methods
- `get_status()` - Get processor availability status
- `cleanup()` - Clean up resources

### Waifu2xConfig

#### Main Methods
- `is_enabled()` - Check if waifu2x is enabled
- `get_default_settings(style)` - Get settings for style
- `should_apply_enhancement()` - Check if enhancement should be applied
- `get_config_summary()` - Get configuration summary

## Examples

### Basic Enhancement
```python
# Simple 2x upscaling with noise reduction
result = await pipeline.generate_image(
    prompt="a beautiful anime character",
    enable_waifu2x=True,
    waifu2x_method="noise_scale",
    waifu2x_scale=2.0,
    waifu2x_noise_level=1
)
```

### Photo Enhancement
```python
# Enhanced for photographic images
result = await pipeline.generate_image(
    prompt="a realistic landscape",
    waifu2x_style="photo",
    waifu2x_noise_level=2,  # Higher noise reduction for photos
    waifu2x_tta=True  # Better quality for photos
)
```

### High Quality Art
```python
# Maximum quality for artwork
result = await pipeline.generate_image(
    prompt="detailed fantasy artwork",
    waifu2x_style="art",
    waifu2x_noise_level=3,  # Maximum noise reduction
    waifu2x_tta=True,  # Test Time Augmentation
    waifu2x_scale=2.0
)
```

## Integration Notes

### Seamless Integration
- Waifu2x processing happens automatically after image generation
- No changes required to existing code
- Graceful fallback ensures reliability
- Performance monitoring included

### Resource Management
- Automatic cleanup of temporary files
- Memory usage monitoring
- Configurable performance limits
- Timeout protection

### Error Handling
- Comprehensive error logging
- Detailed fallback reasons
- Non-blocking error handling
- Graceful degradation

## Future Enhancements

Potential improvements for future versions:
- GPU acceleration support
- Batch processing capabilities
- Custom model loading
- Advanced TTA options
- Real-time processing feedback
- Integration with other upscaling methods

## Support

For issues or questions:
1. Check the troubleshooting section
2. Run the test script for diagnostics
3. Review logs for detailed error information
4. Verify waifu2x installation and configuration
