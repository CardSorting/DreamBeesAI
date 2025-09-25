# DreamBeesArt API Documentation

DreamBeesArt provides a high-performance, OpenAI-compatible API for image generation using state-of-the-art Stable Diffusion models. Our API follows OpenAI's design patterns and can be used as a drop-in replacement for OpenAI's image generation API.

**Note**: DreamBeesArt now uses only OpenAI-compatible endpoints. All legacy endpoints have been removed for a cleaner, more consistent API experience.

## 🚀 Quick Start

### Basic Image Generation

```bash
curl -X POST "https://your-dreambeesart-instance.com/v1/images/generations" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "dreambeesart-sdxl-1.0",
    "prompt": "A beautiful sunset over mountains",
    "size": "1024x1024"
  }'
```

### Response Format

```json
{
  "created": 1704067200,
  "data": [
    {
      "url": "https://your-dreambeesart-instance.com/public/generated/image.png",
      "revised_prompt": "A beautiful sunset over mountains with enhanced colors"
    }
  ],
  "usage": {
    "prompt_tokens": 8,
    "completion_tokens": 0,
    "total_tokens": 8
  }
}
```

## 📋 API Reference

### Base URL

```
https://your-dreambeesart-instance.com
```

### Authentication

DreamBeesArt API uses session-based authentication. Each request is automatically associated with a session, and you can optionally provide a user identifier for tracking purposes.

**Note**: Currently, DreamBeesArt API doesn't require API keys for authentication. All requests are handled through session management.

### Endpoints

#### Create Images

**POST** `/v1/images/generations`

Creates an image given a prompt.

##### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `model` | string | Yes | The model to use for image generation |
| `prompt` | string | Yes | A text description of the desired image(s) |
| `n` | integer | No | The number of images to generate (1-10, default: 1) |
| `size` | string | No | The size of the generated images (default: "1024x1024") |
| `response_format` | string | No | The format in which images are returned (default: "url") |
| `quality` | string | No | The quality of the image (default: "standard") |
| `style` | string | No | The style of the generated images |
| `user` | string | No | A unique identifier representing your end-user |

##### Supported Sizes

- `256x256` - Small square images
- `512x512` - Medium square images  
- `1024x1024` - Large square images
- `1024x1792` - Portrait images
- `1792x1024` - Landscape images

##### Response Formats

- `url` - Returns a URL to the generated image
- `b64_json` - Returns base64-encoded JSON data

##### Quality Options

- `standard` - Standard quality (faster generation)
- `hd` - High definition quality (slower generation)

##### Style Options

- `vivid` - More dramatic and vibrant images
- `natural` - More natural and realistic images

##### DreamBeesArt-Specific Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `negative_prompt` | string | Negative prompt to avoid certain elements |
| `num_inference_steps` | integer | Number of inference steps (1-100, default: 20) |
| `guidance_scale` | float | CFG guidance scale (1.0-20.0, default: 7.0) |
| `seed` | integer | Random seed for reproducibility |
| `scheduler` | string | Sampling scheduler (default: "DPM++ 2M") |
| `lora_scale` | float | LoRA scale for SDXL models (-3.0 to 3.0) |

## 🤖 Available Models

### SDXL Models

| Model | Description | Recommended Sizes |
|-------|-------------|-------------------|
| `dreambeesart-sdxl-1.0` | High-quality general purpose | 1024x1024, 1024x1792, 1792x1024 |
| `dreambeesart-sdxl-anime` | Anime/manga style | 1024x1024 |
| `dreambeesart-sdxl-realistic` | Photorealistic | 1024x1024 |

### SD1.5 Models

| Model | Description | Recommended Sizes |
|-------|-------------|-------------------|
| `dreambeesart-sd15-1.0` | Fast general purpose | 512x512, 256x256 |
| `dreambeesart-sd15-anime` | Anime style | 512x512 |
| `dreambeesart-sd15-realistic` | Realistic portraits | 512x512 |

## 💻 Code Examples

### Python

```python
import requests

response = requests.post(
    'https://your-dreambeesart-instance.com/v1/images/generations',
    headers={'Content-Type': 'application/json'},
    json={
        'model': 'dreambeesart-sdxl-1.0',
        'prompt': 'A majestic dragon flying over a medieval castle',
        'n': 1,
        'size': '1024x1024',
        'response_format': 'url',
        'quality': 'standard'
    }
)

data = response.json()
print(data['data'][0]['url'])
```

### JavaScript

```javascript
const response = await fetch('https://your-dreambeesart-instance.com/v1/images/generations', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'dreambeesart-sdxl-1.0',
    prompt: 'A majestic dragon flying over a medieval castle',
    n: 1,
    size: '1024x1024',
    response_format: 'url',
    quality: 'standard'
  })
});

const data = await response.json();
console.log(data.data[0].url);
```

### cURL

```bash
curl -X POST "https://your-dreambeesart-instance.com/v1/images/generations" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "dreambeesart-sdxl-1.0",
    "prompt": "A majestic dragon flying over a medieval castle",
    "n": 1,
    "size": "1024x1024",
    "response_format": "url",
    "quality": "standard"
  }'
```

## ⚠️ Error Handling

DreamBeesArt API uses standard HTTP status codes and returns errors in OpenAI-compatible format.

### Error Response Format

```json
{
  "error": {
    "message": "Invalid size. Must be one of: 256x256, 512x512, 1024x1024, 1024x1792, 1792x1024",
    "type": "invalid_request_error",
    "code": null,
    "param": "size"
  }
}
```

### Common Error Codes

| Status Code | Error Type | Description |
|-------------|------------|-------------|
| 400 | `invalid_request_error` | Bad request (invalid parameters) |
| 401 | `authentication_error` | Authentication failed |
| 429 | `rate_limit_error` | Rate limit exceeded |
| 500 | `server_error` | Internal server error |
| 408 | `timeout_error` | Request timeout |

## 🚦 Rate Limits

DreamBeesArt API implements rate limiting to ensure fair usage and system stability.

### Current Limits

- **100 requests per hour** per session
- **10 concurrent generations** per session
- **5MB maximum** image size
- **4000 characters** maximum prompt length

### Rate Limit Headers

Rate limit information is included in response headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1704070800
```

## 🔧 Advanced Usage

### Custom Parameters

```python
response = requests.post(
    'https://your-dreambeesart-instance.com/v1/images/generations',
    headers={'Content-Type': 'application/json'},
    json={
        'model': 'dreambeesart-sdxl-1.0',
        'prompt': 'A beautiful landscape',
        'negative_prompt': 'blurry, low quality, distorted',
        'num_inference_steps': 30,
        'guidance_scale': 8.0,
        'seed': 42,
        'scheduler': 'DPM++ 2M',
        'lora_scale': 1.2,
        'size': '1024x1024',
        'response_format': 'b64_json'
    }
)
```

### Batch Generation

```python
import asyncio
import aiohttp

async def generate_multiple_images():
    prompts = [
        "A serene mountain landscape",
        "A bustling city street",
        "A peaceful forest"
    ]
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        for prompt in prompts:
            task = session.post(
                'https://your-dreambeesart-instance.com/v1/images/generations',
                json={
                    'model': 'dreambeesart-sdxl-1.0',
                    'prompt': prompt,
                    'size': '1024x1024'
                }
            )
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        for response in responses:
            data = await response.json()
            print(data['data'][0]['url'])

asyncio.run(generate_multiple_images())
```

## 📊 Response Metadata

DreamBeesArt API includes additional metadata in responses:

```json
{
  "created": 1704067200,
  "data": [...],
  "usage": {...},
  "metadata": {
    "inference_time": 15.2,
    "total_time": 23.7,
    "memory_usage_mb": 2048.5,
    "seed_used": 42,
    "model_used": "dreambeesart-sdxl-1.0",
    "task_id": "task-12345"
  }
}
```

## 🛠️ Development

### Running Examples

```bash
# Install dependencies
pip install aiohttp requests

# Run the examples
python openai_compatible_examples.py
```

### Testing the API

```bash
# Test basic functionality
curl -X POST "http://localhost:8000/v1/images/generations" \
  -H "Content-Type: application/json" \
  -d '{"model": "dreambeesart-sdxl-1.0", "prompt": "test image"}'

# Check API health
curl http://localhost:8000/health

# List available models
curl http://localhost:8000/models
```

## 🔗 Additional Resources

- [Interactive API Documentation](/docs) - Swagger UI documentation
- [ReDoc Documentation](/redoc) - Alternative API documentation
- [System Status](/status) - API health and status
- [Gallery](/gallery) - View generated images
- [Models](/models) - Manage available models
- [Generate](/) - Web interface for image generation

## 📝 Changelog

### v1.0.0 (2024-01-01)
- Initial release with OpenAI-compatible API
- Support for SDXL and SD1.5 models
- Session-based authentication
- Rate limiting and error handling
- Comprehensive documentation

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

If you encounter any issues or have questions:

1. Check the [API Documentation](/api-docs) for detailed information
2. Review the [Error Handling](#-error-handling) section
3. Check the [System Status](/status) for API health
4. Open an issue on our GitHub repository

---

**DreamBeesArt API** - High-performance image generation with OpenAI compatibility
