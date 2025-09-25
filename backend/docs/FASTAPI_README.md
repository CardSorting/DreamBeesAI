# DreamBeesArt Diffusion FastAPI Backend

A high-performance FastAPI backend for the DreamBeesArt Diffusion pipeline, providing REST API endpoints for image generation, model management, and image enhancement.

## 🚀 Features

- **Async Image Generation**: High-performance async/await support
- **Multi-Model Support**: SD1.5, SDXL, and V-prediction models
- **Hot Model Switching**: Switch models without restarting the server
- **Real-time Streaming**: Stream generation progress with Server-Sent Events
- **Waifu2x Enhancement**: AI-powered image upscaling and enhancement
- **Comprehensive API**: Full REST API with OpenAPI documentation
- **Memory Optimization**: Automatic memory management and cleanup
- **Error Handling**: Robust error handling and logging
- **Health Monitoring**: System status and health check endpoints

## 📋 Requirements

- Python 3.8+
- PyTorch with CUDA support (recommended)
- All dependencies from `requirements.txt`

## 🛠️ Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify models are available**:
   ```bash
   python production_pipeline.py --list-models
   ```

3. **Start the FastAPI server**:
   ```bash
   # Simple startup
   python start_fastapi.py
   
   # Or with custom options
   python start_fastapi.py --port 8080 --reload
   ```

4. **Access the API**:
   - API Documentation: http://localhost:8000/docs
   - ReDoc Documentation: http://localhost:8000/redoc
   - Health Check: http://localhost:8000/health

## 🔧 Configuration

### Command Line Options

```bash
python start_fastapi.py [options]

Options:
  --host HOST           Host to bind to (default: 0.0.0.0)
  --port PORT           Port to bind to (default: 8000)
  --workers WORKERS     Number of worker processes (default: 1)
  --reload              Enable auto-reload for development
  --log-level LEVEL     Log level: debug, info, warning, error (default: info)
  --limit-max-requests  Max requests per worker before restart (default: 1000)
  --timeout-keep-alive  Keep-alive timeout in seconds (default: 5)
```

### Environment Variables

You can also configure the server using environment variables:

```bash
export DREAMBEESART_HOST=0.0.0.0
export DREAMBEESART_PORT=8000
export DREAMBEESART_WORKERS=1
export DREAMBEESART_LOG_LEVEL=info
```

## 📚 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/status` | Detailed system status |
| POST | `/cleanup` | Clean up resources |

### Model Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/models` | List all available models |
| GET | `/models/{model_name}` | Get model information |
| POST | `/models/switch` | Switch to a different model |
| POST | `/models/load` | Load a model |

### Image Generation

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/generate` | Generate an image |
| POST | `/generate/stream` | Stream generation progress |
| POST | `/enhance` | Enhance image with waifu2x |

## 📖 Usage Examples

### Basic Image Generation

```python
import requests

# Generate a simple image
response = requests.post("http://localhost:8000/generate", json={
    "prompt": "a beautiful landscape with mountains and a lake",
    "width": 512,
    "height": 512,
    "num_inference_steps": 20,
    "guidance_scale": 7.0,
    "seed": 42
})

result = response.json()
if result["success"]:
    # Save the generated image
    import base64
    image_data = base64.b64decode(result["image_data"])
    with open("generated_image.png", "wb") as f:
        f.write(image_data)
```

### Model Management

```python
# List available models
models = requests.get("http://localhost:8000/models").json()
print("Available models:", list(models["models"].keys()))

# Switch to a specific model
switch_result = requests.post("http://localhost:8000/models/switch", json={
    "model_name": "GALFreak"
})

# Load the model
load_result = requests.post("http://localhost:8000/models/load", json={
    "model_name": "GALFreak"
})
```

### Advanced Generation with Enhancement

```python
# Generate with waifu2x enhancement
response = requests.post("http://localhost:8000/generate", json={
    "prompt": "a cyberpunk cityscape at night, neon lights",
    "negative_prompt": "blurry, low quality",
    "width": 768,
    "height": 768,
    "num_inference_steps": 30,
    "guidance_scale": 8.5,
    "scheduler": "Euler a",
    "enable_waifu2x": True,
    "waifu2x_scale": 2.0,
    "waifu2x_method": "noise_scale"
})
```

### Streaming Generation

```python
import requests
import json

# Stream generation progress
response = requests.post(
    "http://localhost:8000/generate/stream",
    json={
        "prompt": "a futuristic robot",
        "width": 512,
        "height": 512
    },
    stream=True
)

for line in response.iter_lines():
    if line.startswith(b"data: "):
        data = json.loads(line[6:])
        print(f"Status: {data['status']} - {data.get('message', '')}")
        
        if data['status'] == 'complete':
            # Save the final image
            image_data = base64.b64decode(data['image_data'])
            with open("streamed_image.png", "wb") as f:
                f.write(image_data)
            break
```

## 🔍 Request/Response Models

### ImageGenerationRequest

```python
{
    "prompt": "string",                    # Required: Text prompt
    "negative_prompt": "string",           # Optional: Negative prompt
    "width": 512,                          # Image width (multiple of 8)
    "height": 512,                         # Image height (multiple of 8)
    "num_inference_steps": 20,             # Number of inference steps
    "guidance_scale": 7.0,                 # CFG guidance scale
    "seed": 42,                           # Optional: Random seed
    "scheduler": "DPM++ 2M",              # Sampling scheduler
    "model_name": "string",               # Optional: Model to use
    "lora_scale": 1.5,                    # Optional: LoRA scale for SDXL
    "enable_waifu2x": true,               # Enable waifu2x enhancement
    "waifu2x_method": "noise_scale",      # Waifu2x method
    "waifu2x_noise_level": 1,             # Noise reduction level
    "waifu2x_scale": 2.0,                 # Scale factor
    "waifu2x_style": "art",               # Style (art, photo, face)
    "waifu2x_tta": false,                 # Enable TTA
    "return_image": true,                 # Return base64 image
    "return_metadata": true               # Return generation metadata
}
```

### ImageGenerationResponse

```python
{
    "success": true,
    "image_data": "base64_string",         # Base64 encoded image
    "metadata": {                          # Generation metadata
        "inference_time": 15.2,
        "waifu2x_time": 8.5,
        "total_time": 23.7,
        "memory_usage_mb": 2048.5,
        "peak_memory_mb": 3072.1,
        "seed_used": 42,
        "actual_dimensions": {"width": 512, "height": 512},
        "waifu2x_enhancement": {...},
        "parameters": {...}
    },
    "error": null
}
```

## 🎯 Supported Models

The API supports multiple model architectures:

### SD1.5 Models
- **GALFreak** (recommended fallback)
- **GALDoll**
- Recommended resolutions: 512x512, 683x512, 512x683, etc.
- Recommended CFG: 7-15
- Recommended steps: 20-50

### SDXL Models
- **DreamAni**, **DreamDestiny**, **DreamFur**, **DreamWeb**
- Recommended resolutions: 1024x1024, 1024x1536, 1536x1024, etc.
- Recommended CFG: 3-5.5
- Recommended steps: 28
- LoRA support: add-detail-xl.safetensors

### V-prediction Models
- **DreamVisor**
- Recommended resolutions: 512x512, 768x768, 1024x1024, etc.
- Recommended CFG: 5-7
- Recommended steps: 30
- Special prediction type: v_prediction

## 🔧 Advanced Configuration

### Memory Management

The API automatically manages memory with:
- Automatic model cleanup
- GPU memory optimization
- Memory usage monitoring
- Configurable memory limits

### Performance Optimization

- Async/await for high concurrency
- Memory-efficient attention slicing
- XFormers support (if available)
- Model CPU offload for limited VRAM
- Batched tensor operations

### Error Handling

Comprehensive error handling includes:
- Validation of input parameters
- Model loading error recovery
- Memory overflow protection
- Timeout handling
- Graceful degradation

## 📊 Monitoring and Logging

### Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
    "status": "healthy",
    "pipeline_loaded": true,
    "current_model": "GALFreak",
    "memory_usage_mb": 2048.5,
    "available_models": 5,
    "device": "cuda",
    "uptime_seconds": 3600.0
}
```

### System Status

```bash
curl http://localhost:8000/status
```

Provides detailed information about:
- Pipeline state
- Current model
- Available models
- Memory usage
- Device information
- Waifu2x status
- Performance statistics

### Logging

The API provides comprehensive logging:
- Request/response logging
- Performance metrics
- Error tracking
- Memory usage monitoring
- Model loading events

## 🚀 Production Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn fastapi_backend:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Using Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "start_fastapi.py", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Configuration

For production, set appropriate environment variables:

```bash
export DREAMBEESART_WORKERS=4
export DREAMBEESART_LOG_LEVEL=warning
export DREAMBEESART_LIMIT_MAX_REQUESTS=1000
```

## 🧪 Testing

Run the example usage script to test the API:

```bash
python example_api_usage.py
```

This will:
1. Check server health
2. Test basic image generation
3. Test model management
4. Test advanced generation features
5. Test image enhancement
6. Test system monitoring
7. Test error handling

## 🔍 Troubleshooting

### Common Issues

1. **CUDA Out of Memory**:
   - Reduce batch size
   - Enable model CPU offload
   - Use smaller image dimensions
   - Reduce number of inference steps

2. **Model Loading Errors**:
   - Check model files exist in `model/` directory
   - Verify model file integrity
   - Check available disk space
   - Restart the server

3. **Waifu2x Not Working**:
   - Check waifu2x dependencies are installed
   - Verify GPU memory is available
   - Try different waifu2x methods
   - Disable waifu2x if not needed

### Debug Mode

Enable debug logging:

```bash
python start_fastapi.py --log-level debug
```

### Memory Monitoring

Monitor memory usage:

```bash
curl http://localhost:8000/status | jq '.memory_usage_mb'
```

## 📝 API Documentation

The API provides interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Both interfaces allow you to:
- Explore all endpoints
- Test API calls directly
- View request/response schemas
- Download OpenAPI specification

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the troubleshooting section
- Review the API documentation
- Open an issue on GitHub
- Check the logs for error details

---

**Happy Generating! 🎨✨**
