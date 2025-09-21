# DreamFast RunPod Serverless Worker

A specialized serverless Docker worker for the DreamFast SDXL pipeline, optimized for RunPod's infrastructure with concurrent processing, ADetailer integration, and Waifu2x upscaling.

## 🚀 Features

- **Concurrent Processing**: Dynamic concurrency adjustment based on system metrics
- **SDXL Pipeline**: Optimized streaming implementation with 88.8% loading time improvement
- **ADetailer Integration**: Face/person detection and enhancement
- **Waifu2x Upscaling**: AI-powered image upscaling (2x, 4x)
- **Memory Optimization**: Smart memory management with automatic cleanup
- **Progress Updates**: Real-time progress reporting for long-running tasks
- **Error Handling**: Robust error handling with graceful degradation

## 📋 Quick Start

### 1. Local Development (Optional)

For local development and testing:

```bash
# Install development dependencies (excludes RunPod SDK)
pip install -r requirements-dev.txt

# Test the handler locally (uses mock RunPod SDK)
python runpod_handler.py
```

### 2. Build and Deploy

```bash
# Set your Docker username
export DOCKER_USERNAME=your-docker-username

# Run the deployment script
./runpod_deploy.sh
```

### 3. RunPod Configuration

1. Go to [RunPod Console](https://runpod.io/console/serverless)
2. Click **New Endpoint**
3. Choose **Import from Docker Registry**
4. Container Image: `docker.io/your-username/dreamfast-serverless:latest`
5. Recommended GPU: **16GB+** (RTX 4080/4090, A100, etc.)
6. Set **Endpoint Type** to **Queue**

### 4. Test Your Worker

Use the provided test inputs:

**Basic Generation** (`test_input.json`):
```json
{
    "input": {
        "prompt": "A beautiful landscape with mountains and a lake, highly detailed, photorealistic",
        "negative_prompt": "blurry, low quality, distorted, ugly",
        "width": 1024,
        "height": 1024,
        "num_inference_steps": 20,
        "guidance_scale": 7.5,
        "seed": 42,
        "model_type": "sdxl"
    }
}
```

**Advanced Processing** (`test_input_advanced.json`):
```json
{
    "input": {
        "prompt": "Portrait of a young woman with beautiful eyes, detailed face, professional photography",
        "use_adetailer": true,
        "use_upscaling": true,
        "upscale_factor": 2
    }
}
```

## 🔧 API Reference

### Input Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | **required** | Main generation prompt |
| `negative_prompt` | string | `""` | Negative prompt to avoid |
| `width` | integer | `1024` | Image width (multiples of 64) |
| `height` | integer | `1024` | Image height (multiples of 64) |
| `num_inference_steps` | integer | `20` | Number of denoising steps |
| `guidance_scale` | float | `7.5` | How closely to follow the prompt |
| `seed` | integer | `null` | Random seed (null for random) |
| `model_path` | string | `null` | Path to specific model file |
| `use_adetailer` | boolean | `false` | Enable ADetailer face enhancement |
| `use_upscaling` | boolean | `false` | Enable Waifu2x upscaling |
| `upscale_factor` | integer | `2` | Upscaling factor (2 or 4) |

### Output Format

```json
{
    "image": "base64_encoded_image_data",
    "prompt": "used_prompt",
    "seed": 123456,
    "processing": {
        "adetailer_used": true,
        "upscaling_used": true,
        "upscale_factor": 2
    },
    "system_info": {
        "memory_usage_mb": 2048.5,
        "gpu_memory_mb": 6144.2,
        "concurrent_requests": 3
    }
}
```

## 📊 Performance Metrics

### Concurrency Management

The worker automatically adjusts concurrency based on:
- **Request Rate**: Scales up during high traffic
- **Memory Usage**: Scales down when memory exceeds 6GB
- **GPU Memory**: Monitors GPU memory usage
- **System Load**: Balances performance vs stability

### Expected Performance

| Configuration | Generation Time | Memory Usage | Concurrent Requests |
|---------------|----------------|---------------|-------------------|
| **Basic SDXL** | 8-15 seconds | 2-4 GB | 4-6 |
| **+ ADetailer** | +3-5 seconds | +1-2 GB | 2-4 |
| **+ Upscaling** | +5-10 seconds | +2-3 GB | 1-2 |
| **Full Pipeline** | 20-30 seconds | 6-8 GB | 1-2 |

## 🛠️ Advanced Configuration

### Environment Variables

```bash
# Memory optimization
PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
CUDA_MODULE_LOADING=LAZY
CUDA_LAUNCH_BLOCKING=0

# Performance tuning
TORCH_CUDNN_V8_API_ENABLED=1
MALLOC_MMAP_THRESHOLD_=131072
```

### Available Models

The worker includes several pre-loaded models:

**NOOBAIXL Models** (SDXL-based):
- `DreamAni.safetensors` - Anime-style generation
- `DreamDestiny.safetensors` - Fantasy and destiny themes
- `DreamFur.safetensors` - Furry and anthropomorphic characters
- `DreamWeb.safetensors` - Web and digital art styles *(NEW)*

**SD1.5 Models**:
- `GALDoll.safetensors` - Doll and figure aesthetics
- `GALFreak.safetensors` - Alternative character styles

**LoRA Models**:
- `add-detail-xl.safetensors` - Detail enhancement for SDXL

### Custom Model Usage

To use specific models, provide the full path:

```json
{
    "input": {
        "prompt": "Your prompt here",
        "model_path": "/app/model/NOOBAIXL/DreamWeb.safetensors"
    }
}
```

**Available Model Paths**:
- `/app/model/NOOBAIXL/DreamAni.safetensors`
- `/app/model/NOOBAIXL/DreamDestiny.safetensors`
- `/app/model/NOOBAIXL/DreamFur.safetensors`
- `/app/model/NOOBAIXL/DreamWeb.safetensors` *(NEW)*
- `/app/model/sd15/GALDoll.safetensors`
- `/app/model/sd15/GALFreak.safetensors`

## 🔍 Monitoring and Debugging

### Health Check

The container includes a health check that verifies CUDA availability:

```bash
docker run --rm --gpus all your-image python -c "import torch; print('CUDA:', torch.cuda.is_available())"
```

### Logs

Monitor worker logs for performance metrics:

```
[INFO] Concurrency metrics - Rate: 12.5/min, Memory: 3245.1MB, GPU: 5120.3MB
[INFO] Job abc123 completed successfully
[WARNING] High memory usage detected, scaling down concurrency
```

### Progress Updates

The worker provides real-time progress updates:

1. "Initializing generation..."
2. "Generating image..."
3. "Processing with ADetailer..."
4. "Upscaling image..."
5. "Finalizing output..."

## 🚨 Troubleshooting

### Common Issues

**Out of Memory Errors**:
- Reduce `num_inference_steps`
- Lower image resolution
- Disable ADetailer or upscaling
- Use smaller batch sizes

**Slow Performance**:
- Check GPU utilization
- Monitor concurrent requests
- Verify CUDA installation
- Check memory usage

**Model Loading Failures**:
- Verify model file exists
- Check file permissions
- Ensure sufficient disk space
- Validate model format

### Support

For issues specific to the DreamFast pipeline, check:
- [DreamFast Documentation](README.md)
- [Streaming Implementation](STREAMING_SUMMARY.md)
- [Performance Analysis](REALISTIC_APPROACHES_ANALYSIS.md)

## 📈 Cost Optimization

### GPU Selection

| GPU Type | Cost/Hour | Recommended Use |
|----------|-----------|-----------------|
| **RTX 4080** | $0.39 | Development/Testing |
| **RTX 4090** | $0.79 | Production (Best Value) |
| **A100 40GB** | $1.89 | High-Concurrency Production |
| **A100 80GB** | $2.89 | Maximum Performance |

### Usage Patterns

- **Development**: RTX 4080 with basic settings
- **Production**: RTX 4090 with optimized concurrency
- **High-Volume**: A100 with maximum concurrency

## 🔐 Security Considerations

- Input validation prevents malicious prompts
- Memory limits prevent resource exhaustion
- No persistent storage of generated images
- Automatic cleanup after processing

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions welcome! Please see the main [README.md](README.md) for contribution guidelines.

---

*Built with ❤️ for the RunPod serverless platform*
