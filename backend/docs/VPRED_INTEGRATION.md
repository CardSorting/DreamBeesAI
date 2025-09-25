# V-pred Diffusion Models Integration

## Overview

The DreamBeesArt production pipeline has been updated to support V-prediction (V-pred) diffusion models, specifically the DreamVisor.safetensors model. V-pred models use velocity prediction instead of noise prediction, offering improved image quality and stability.

## Features Added

### 1. V-pred Model Support
- **Architecture**: New `vpred` architecture type
- **Model Discovery**: Automatic detection of V-pred models in `/model/VPRED/` directory
- **Scheduler Configuration**: Automatic v-prediction scheduler setup
- **Default Settings**: Optimized parameters for V-pred models

### 2. Recommended V-pred Settings
- **Steps**: 30 (optimized for quality)
- **CFG Scale**: 5-7 (default: 6.0)
- **Sampler**: Euler Ancestral (Euler a)
- **Prediction Type**: v_prediction

### 3. Default Prompts
V-pred models come with optimized default prompts:

**Positive Prompt:**
```
masterpiece,best quality,newest,absurdres,highres,very awa
```

**Negative Prompt:**
```
low quality,worst quality,normal quality,text,jpeg artifacts,bad anatomy,old,early,copyright name,watermark,artist name,signature
```

## Model Configuration

### DreamVisor.safetensors
- **Location**: `/model/VPRED/DreamVisor.safetensors`
- **Architecture**: V-pred
- **Recommended Resolution**: 512x512 to 1024x1024
- **CFG Range**: 5-7
- **Steps**: 30
- **Samplers**: Euler a, Euler, DPM++ 2M

## Usage Examples

### Command Line
```bash
# Use V-pred model with defaults
python production_pipeline.py --model-name DreamVisor --prompt "beautiful anime girl" --output test.png

# Custom V-pred settings
python production_pipeline.py \
  --model-name DreamVisor \
  --prompt "masterpiece, best quality, anime girl" \
  --negative-prompt "low quality, blurry" \
  --steps 30 \
  --cfg-scale 6.0 \
  --scheduler "Euler a" \
  --width 768 \
  --height 768 \
  --output vpred_test.png
```

### Python API
```python
from production_pipeline import ProductionDiffusionPipeline

# Initialize pipeline
pipeline = ProductionDiffusionPipeline()

# Load V-pred model
await pipeline.load_model("DreamVisor")

# Generate with V-pred defaults
result = await pipeline.generate_image(
    prompt="beautiful anime girl, masterpiece",
    width=768,
    height=768,
    model_name="DreamVisor"
)

# Save result
result["image"].save("vpred_output.png")
```

### RunPod API
```json
{
  "input": {
    "prompt": "beautiful anime girl, masterpiece, best quality",
    "negative_prompt": "low quality, blurry, bad anatomy",
    "model_type": "vpred",
    "model_path": "/app/model/VPRED/DreamVisor.safetensors",
    "width": 768,
    "height": 768,
    "num_inference_steps": 30,
    "guidance_scale": 6.0,
    "use_adetailer": true,
    "use_upscaling": true
  }
}
```

## Technical Implementation

### 1. Model Discovery
```python
# V-pred models are automatically discovered in:
/model/VPRED/*.safetensors

# Each model gets configured with:
{
    "architecture": "vpred",
    "prediction_type": "v_prediction",
    "recommended_cfg": {"min": 5, "max": 7, "default": 6},
    "recommended_steps": {"min": 30, "max": 30, "default": 30},
    "recommended_samplers": ["Euler a", "Euler", "DPM++ 2M"]
}
```

### 2. Scheduler Configuration
```python
# V-pred models use Euler Ancestral with v-prediction
scheduler = EulerAncestralDiscreteScheduler.from_config(config)
scheduler.config.prediction_type = "v_prediction"
pipeline.scheduler = scheduler
```

### 3. Default Parameter Application
```python
# Automatic application of V-pred defaults when using default values
if self.current_architecture == "vpred":
    if num_inference_steps == 20:  # Default
        num_inference_steps = 30   # V-pred recommended
    
    if guidance_scale == 7.0:      # Default
        guidance_scale = 6.0       # V-pred recommended
    
    if scheduler == "DPM++ 2M":    # Default
        scheduler = "Euler a"      # V-pred recommended
```

## Docker Integration

### Updated Dockerfile
- Added `/app/model/VPRED` directory creation
- Updated model inventory logging
- Enhanced model registry creation

### Model Registry
```json
{
  "noobaixl": [...],
  "sd15": [...],
  "vpred": [
    {
      "name": "DreamVisor",
      "path": "/app/model/VPRED/DreamVisor.safetensors",
      "size": 1234567890
    }
  ],
  "lora": [...]
}
```

## Quality Improvements

V-pred models provide several quality improvements:

1. **Enhanced Backgrounds**: Better background detail and coherence
2. **Improved Accuracy**: More accurate subject representation
3. **Stabilized Limbs**: Better anatomy and pose consistency
4. **Reduced Watermarks**: Less watermark artifacts
5. **Better Detail**: Enhanced fine details and textures

## Performance Considerations

- **Memory Usage**: Similar to SD1.5 models
- **Inference Time**: Slightly longer due to 30 steps (vs 20 default)
- **Quality vs Speed**: Optimized for quality over speed
- **GPU Requirements**: Same as SD1.5 models

## Testing

Run the V-pred integration test:
```bash
python test_vpred_integration.py
```

This test verifies:
- Model discovery
- Pipeline initialization
- Model loading
- Image generation with defaults
- Custom prompt generation

## Troubleshooting

### Common Issues

1. **Model Not Found**
   - Ensure DreamVisor.safetensors is in `/model/VPRED/`
   - Check file permissions

2. **Scheduler Errors**
   - V-pred models require v-prediction scheduler
   - Use Euler a, Euler, or DPM++ 2M samplers

3. **Quality Issues**
   - Use recommended settings (30 steps, CFG 5-7)
   - Apply default prompts for best results
   - Enable ADetailer for face enhancement

### Log Messages
```
✅ Set Euler Ancestral scheduler with v-prediction for V-pred model
🎯 Using V-pred recommended steps: 30
🎯 Using V-pred recommended CFG: 6.0
🎯 Using V-pred recommended scheduler: Euler a
```

## Future Enhancements

- Support for additional V-pred models
- V-pred specific LoRA adapters
- Advanced V-pred scheduler configurations
- Quality metrics for V-pred outputs
