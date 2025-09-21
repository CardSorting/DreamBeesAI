# DreamFast Docker Container

This directory contains Docker configuration files for containerizing the DreamFast optimized SDXL streaming pipeline.

## 📦 Container Contents

- **Optimized Python 3.11** runtime environment
- **PyTorch** with CPU support (configurable for CUDA)
- **All DreamFast dependencies** pre-installed
- **Multi-stage build** for optimized image size
- **Security hardened** with non-root user
- **Health checks** and monitoring ready

## 🚀 Quick Start

### Build the Container
```bash
# Build the production image
docker build -t dreamfast .

# Or use docker-compose
docker-compose build
```

### Run the Container
```bash
# Show help
docker run --rm dreamfast

# Run production pipeline
docker run --rm -v $(pwd)/model:/app/model -v $(pwd)/outputs:/app/outputs dreamfast production

# Run performance tests
docker run --rm dreamfast test

# Interactive shell
docker run --rm -it dreamfast shell
```

### Using Docker Compose
```bash
# Start the service
docker-compose up dreamfast

# Run in development mode
docker-compose --profile dev up dreamfast-dev

# Run specific commands
docker-compose run --rm dreamfast test
docker-compose run --rm dreamfast streaming
```

## 📁 Volume Mounts

### Required Volumes
- **Model Directory**: `-v /path/to/models:/app/model:ro`
  - Mount your SDXL model files (.safetensors)
  - Read-only for security

- **Output Directory**: `-v /path/to/outputs:/app/outputs`
  - Generated images and results
  - Read-write access needed

### Optional Volumes
- **Cache Directory**: `-v /path/to/cache:/app/cache`
  - PyTorch, Transformers, and HuggingFace caches
  - Speeds up subsequent runs

- **Test Outputs**: `-v /path/to/test_outputs:/app/test_outputs`
  - Test results and benchmarks

## 🎛️ Environment Variables

### Core Configuration
- `TORCH_HOME=/app/cache/torch` - PyTorch model cache
- `TRANSFORMERS_CACHE=/app/cache/transformers` - Transformers cache
- `HF_HOME=/app/cache/huggingface` - HuggingFace cache
- `PYTHONUNBUFFERED=1` - Real-time Python output

### GPU Configuration
- `CUDA_VISIBLE_DEVICES=0` - GPU selection
- `NVIDIA_VISIBLE_DEVICES=all` - NVIDIA Docker runtime

## 🖥️ GPU Support

### NVIDIA GPU Setup
1. Install [NVIDIA Docker runtime](https://github.com/NVIDIA/nvidia-docker)
2. Modify the Dockerfile to use CUDA PyTorch:
   ```dockerfile
   # Replace CPU PyTorch installation with:
   RUN pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
3. Use GPU-enabled docker-compose:
   ```bash
   # Uncomment GPU settings in docker-compose.yml
   docker-compose up dreamfast
   ```

### Run with GPU
```bash
# Docker run with GPU
docker run --gpus all --rm dreamfast test

# Docker compose with GPU
docker-compose run --rm dreamfast test
```

## 🔧 Available Commands

### Production Commands
- `production` - Run the main production pipeline
- `test` - Run comprehensive performance tests
- `streaming` - Test optimized streaming functionality
- `adetailer` - Test ADetailer integration
- `waifu2x` - Test Waifu2x upscaling

### Development Commands
- `shell` - Interactive bash shell
- `help` - Show usage information

### Examples
```bash
# Run production with custom model
docker run --rm -v $(pwd)/model:/app/model dreamfast production --model model/custom.safetensors

# Performance benchmark
docker run --rm dreamfast test

# Development shell
docker run --rm -it dreamfast shell
```

## 📊 Resource Requirements

### Minimum Requirements
- **RAM**: 4GB (8GB recommended)
- **CPU**: 2 cores (4+ recommended)
- **Storage**: 10GB for base image + models
- **GPU**: Optional (NVIDIA with 6GB+ VRAM recommended)

### Production Recommendations
- **RAM**: 16GB+ for large models
- **CPU**: 8+ cores for optimal performance
- **Storage**: NVMe SSD for model loading speed
- **GPU**: RTX 4070+ or equivalent

## 🔍 Troubleshooting

### Common Issues

#### Model Loading Errors
```bash
# Check if models are properly mounted
docker run --rm -v $(pwd)/model:/app/model dreamfast shell
ls -la /app/model
```

#### Memory Issues
```bash
# Increase Docker memory limit
docker run --rm --memory=8g dreamfast test
```

#### Permission Errors
```bash
# Fix output directory permissions
sudo chown -R $(whoami):$(whoami) outputs/
```

### Debug Mode
```bash
# Run with debug output
docker run --rm -e PYTHONUNBUFFERED=1 dreamfast test

# Interactive debugging
docker run --rm -it dreamfast shell
```

## 🏗️ Build Variants

### CPU-Only Build (Default)
```bash
docker build -t dreamfast:cpu .
```

### GPU Build
```bash
# Modify Dockerfile for CUDA support first
docker build -t dreamfast:gpu .
```

### Development Build
```bash
# Build with development tools
docker build --target builder -t dreamfast:dev .
```

## 📈 Performance Optimization

### Container Optimization
- Multi-stage build reduces image size
- Non-root user improves security
- Health checks ensure reliability
- Volume caching speeds up runs

### Runtime Optimization
- Mount model cache volumes
- Use SSD storage for models
- Allocate sufficient RAM
- Enable GPU acceleration

## 🔒 Security Considerations

- Runs as non-root user `dreamfast`
- Read-only model mounts
- Minimal attack surface
- No unnecessary packages
- Health check monitoring

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [NVIDIA Docker](https://github.com/NVIDIA/nvidia-docker)
- [PyTorch Docker Images](https://hub.docker.com/r/pytorch/pytorch)
- [DreamFast Main README](README.md)

## 🤝 Support

For Docker-specific issues:
1. Check container logs: `docker logs <container_name>`
2. Verify volume mounts and permissions
3. Ensure sufficient resources are allocated
4. Test with minimal configuration first

For general DreamFast issues, refer to the main project documentation.
