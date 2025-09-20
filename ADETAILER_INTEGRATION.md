# ADetailer Integration for DreamFast Pipeline

This document describes the ADetailer integration that provides automatic face and detail enhancement for generated images.

## Overview

ADetailer (Automatic Detail Enhancement) is now integrated into the production pipeline, providing automatic detection and enhancement of faces and other details in generated images. This integration works seamlessly with the existing waifu2x enhancement and can be used via both Python API and CLI.

## Features

- **Automatic Face Detection**: Uses YOLO-based models to detect faces in generated images
- **Face Enhancement**: Automatically inpaints detected faces with higher quality
- **Multiple Detection Models**: Support for face, person, hand, and MediaPipe face detection
- **Configurable Parameters**: Full control over detection confidence, mask settings, and inpainting parameters
- **Pipeline Integration**: Works seamlessly with existing waifu2x enhancement
- **CLI Support**: Full command-line interface with all parameters
- **Graceful Fallback**: Continues generation even if ADetailer fails

## Files Added

### Core Components
- `adetailer_processor.py` - External ADetailer processor class
- `production_pipeline.py` - Updated with ADetailer integration
- `test_adetailer_integration.py` - Comprehensive test suite
- `example_adetailer_usage.py` - Usage examples
- `ADETAILER_INTEGRATION.md` - This documentation

### ADetailer SDXL Directory
- `adetailer_sdxl/asdff/base.py` - Base ADetailer pipeline
- `adetailer_sdxl/asdff/utils.py` - Utility functions
- `adetailer_sdxl/asdff/yolo.py` - YOLO detection implementation
- `adetailer_sdxl/requirements.txt` - Dependencies

## Installation

1. **Install All Dependencies** (Recommended):
   ```bash
   pip install -r requirements.txt
   ```
   This installs all dependencies for the main pipeline and ADetailer integration.

2. **For CUDA Support** (GPU acceleration):
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **For CPU-only Installation**:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   ```

4. **Verify Installation**:
   ```bash
   python test_adetailer_integration.py
   ```

### Requirements Migration

The requirements have been unified to avoid version conflicts:
- **Main requirements.txt**: Contains all dependencies for both the main pipeline and ADetailer
- **adetailer_sdxl/requirements.txt**: Now references the main requirements file
- **Migration script**: Use `python migrate_requirements.py` to analyze and migrate from old setups

## Usage

### Python API

#### Basic Usage
```python
from production_pipeline import ProductionDiffusionPipeline

# Initialize with ADetailer enabled
pipeline = ProductionDiffusionPipeline(
    enable_adetailer=True,
    enable_waifu2x=True
)

# Generate image with face enhancement
result = await pipeline.generate_image(
    prompt="portrait of a beautiful woman, detailed face",
    negative_prompt="blurry, distorted face",
    enable_adetailer=True,
    adetailer_detection_model="face",
    adetailer_confidence=0.3,
    adetailer_inpaint_strength=0.4
)

# Save result
result["image"].save("enhanced_portrait.png")
```

#### Advanced Usage
```python
# Custom face prompt and settings
result = await pipeline.generate_image(
    prompt="portrait of a young woman",
    enable_adetailer=True,
    adetailer_detection_model="mediapipe_face",
    adetailer_confidence=0.25,
    adetailer_mask_dilation=6,
    adetailer_mask_blur=6,
    adetailer_mask_padding=40,
    adetailer_inpaint_strength=0.35,
    adetailer_inpaint_steps=25,
    adetailer_face_prompt="beautiful detailed face, perfect eyes, smooth skin",
    adetailer_face_negative_prompt="blurry face, distorted features"
)
```

### Command Line Interface

#### Basic Command
```bash
python production_pipeline.py \
  --prompt "portrait of a beautiful anime girl, detailed face" \
  --negative-prompt "blurry, low quality, distorted face" \
  --output "output_with_adetailer.png" \
  --enable-adetailer \
  --adetailer-model face \
  --adetailer-confidence 0.3 \
  --adetailer-strength 0.4
```

#### Advanced Command
```bash
python production_pipeline.py \
  --prompt "portrait of a young woman" \
  --output "advanced_adetailer.png" \
  --enable-adetailer \
  --adetailer-model mediapipe_face \
  --adetailer-confidence 0.25 \
  --adetailer-mask-dilation 6 \
  --adetailer-mask-blur 6 \
  --adetailer-mask-padding 40 \
  --adetailer-strength 0.35 \
  --adetailer-steps 25 \
  --adetailer-face-prompt "beautiful detailed face, perfect eyes" \
  --adetailer-face-negative-prompt "blurry face, distorted features" \
  --enable-waifu2x
```

#### Disable ADetailer
```bash
python production_pipeline.py \
  --prompt "your prompt here" \
  --output "no_adetailer.png" \
  --disable-adetailer
```

## Parameters

### Detection Models
- `face` - General face detection (default)
- `person` - Full person detection with segmentation
- `hand` - Hand detection
- `mediapipe_face` - MediaPipe-based face detection

### Core Parameters
- `adetailer_confidence` (0.0-1.0): Detection confidence threshold (default: 0.3)
- `adetailer_inpaint_strength` (0.0-1.0): Inpainting strength (default: 0.4)
- `adetailer_inpaint_steps` (int): Number of inpainting steps (default: 20)
- `adetailer_inpaint_cfg` (float): CFG scale for inpainting (default: 7.0)

### Mask Parameters
- `adetailer_mask_dilation` (int): Mask dilation amount (default: 4)
- `adetailer_mask_blur` (int): Mask blur amount (default: 4)
- `adetailer_mask_padding` (int): Padding around detected areas (default: 32)

### Prompt Parameters
- `adetailer_face_prompt` (str): Specific prompt for face enhancement
- `adetailer_face_negative_prompt` (str): Specific negative prompt for faces

## Processing Pipeline

1. **Image Generation**: Standard diffusion model generates base image
2. **Face Detection**: ADetailer detects faces using selected model
3. **Mask Creation**: Creates masks around detected faces with dilation/blur/padding
4. **Face Inpainting**: Inpaints detected areas with face-specific prompts
5. **Waifu2x Enhancement**: Optional overall image upscaling (if enabled)

## Performance

### Timing
- Face detection: ~0.1-0.5s per image
- Face inpainting: ~1-3s per detected face
- Total overhead: ~1-5s depending on number of faces

### Memory
- Additional VRAM usage: ~500MB-1GB
- Automatic cleanup after processing
- Graceful fallback on memory issues

## Testing

Run the comprehensive test suite:
```bash
python test_adetailer_integration.py
```

This will test:
- ADetailer processor initialization
- Pipeline integration
- Face generation and enhancement
- Different detection models
- Performance benchmarks

## Examples

See `example_adetailer_usage.py` for detailed usage examples including:
- Basic face enhancement
- Advanced settings
- Multiple detection models
- CLI equivalents

## Troubleshooting

### ADetailer Not Available
```
⚠️  ADetailer not available - processor will be disabled
```
**Solution**: Install ADetailer dependencies:
```bash
cd adetailer_sdxl
pip install -r requirements.txt
```

### No Faces Detected
```
ℹ️  No faces detected or processing failed - using original image
```
**Solutions**:
- Lower `adetailer_confidence` (try 0.2 or 0.1)
- Try different detection model (`mediapipe_face` is more sensitive)
- Check if image actually contains faces
- Increase image resolution

### Memory Issues
```
❌ ADetailer enhancement failed: CUDA out of memory
```
**Solutions**:
- Enable `--disable-waifu2x` to save memory
- Reduce `adetailer_inpaint_steps`
- Use CPU device for ADetailer
- Generate smaller images first

### Poor Face Quality
**Solutions**:
- Increase `adetailer_inpaint_steps` (try 25-30)
- Use specific `adetailer_face_prompt`
- Adjust `adetailer_inpaint_strength` (try 0.3-0.5)
- Increase `adetailer_mask_padding`

## Integration Notes

- **Processing Order**: ADetailer runs before waifu2x for better face quality
- **Fallback Behavior**: If ADetailer fails, original image is used
- **Performance Impact**: Adds 1-5 seconds per image depending on faces detected
- **Memory Management**: Automatic cleanup prevents memory leaks
- **Model Loading**: Detection models are downloaded automatically on first use

## Future Enhancements

Potential improvements for future versions:
- Support for multiple face prompts
- Body/clothing detection and enhancement
- Integration with ControlNet for pose preservation
- Batch processing optimization
- Custom detection model training
