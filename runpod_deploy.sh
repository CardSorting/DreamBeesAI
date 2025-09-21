#!/bin/bash

# DreamFast RunPod Deployment Script
# ==================================

set -e

echo "🚀 DreamFast RunPod Deployment Script"
echo "======================================"

# Configuration
DOCKER_USERNAME=${DOCKER_USERNAME:-"your-docker-username"}
IMAGE_NAME="dreamfast-serverless"
IMAGE_TAG="latest"
FULL_IMAGE_NAME="${DOCKER_USERNAME}/${IMAGE_NAME}:${IMAGE_TAG}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker username is set
if [ "$DOCKER_USERNAME" = "your-docker-username" ]; then
    print_error "Please set your Docker username:"
    echo "export DOCKER_USERNAME=your-actual-username"
    echo "Then run this script again."
    exit 1
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

print_status "Building Docker image for DreamFast serverless worker..."

# Build the Docker image
if docker build --platform linux/amd64 -t "$FULL_IMAGE_NAME" .; then
    print_success "Docker image built successfully: $FULL_IMAGE_NAME"
else
    print_error "Failed to build Docker image"
    exit 1
fi

# Test the image locally (optional)
print_status "Testing the image locally..."
if docker run --rm --gpus all -v "$(pwd)/test_input.json:/app/test_input.json" "$FULL_IMAGE_NAME" python -c "
import torch
import json
import os
print(f'PyTorch version: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'CUDA version: {torch.version.cuda}')
    print(f'GPU count: {torch.cuda.device_count()}')
    print(f'Current GPU: {torch.cuda.current_device()}')
    print(f'GPU name: {torch.cuda.get_device_name()}')

# Check model registry
if os.path.exists('/app/model_registry.json'):
    with open('/app/model_registry.json', 'r') as f:
        models = json.load(f)
    print(f'\\nModel Registry:')
    print(f'- NOOBAIXL models: {len(models.get(\"noobaixl\", []))}')
    print(f'- SD1.5 models: {len(models.get(\"sd15\", []))}')
    print(f'- LoRA models: {len(models.get(\"lora\", []))}')
    
    if models.get('noobaixl'):
        print('\\nNOOBAIXL Models:')
        for model in models['noobaixl']:
            size_mb = model['size'] / (1024*1024)
            print(f'  - {model[\"name\"]}: {size_mb:.1f} MB')
else:
    print('Model registry not found')
"; then
    print_success "Image test completed successfully"
else
    print_warning "Image test failed, but continuing with deployment"
fi

# Push to Docker Hub
print_status "Pushing image to Docker Hub..."
if docker push "$FULL_IMAGE_NAME"; then
    print_success "Image pushed successfully to Docker Hub"
else
    print_error "Failed to push image to Docker Hub"
    exit 1
fi

# Display deployment information
echo ""
print_success "🎉 Deployment completed successfully!"
echo ""
echo "📋 Deployment Summary:"
echo "====================="
echo "Docker Image: $FULL_IMAGE_NAME"
echo "Platform: linux/amd64 (RunPod compatible)"
echo ""
echo "🔧 RunPod Configuration:"
echo "========================"
echo "1. Go to RunPod Console → Serverless → New Endpoint"
echo "2. Choose 'Import from Docker Registry'"
echo "3. Container Image: docker.io/$FULL_IMAGE_NAME"
echo "4. Recommended GPU: 16GB+ (RTX 4080/4090, A100, etc.)"
echo "5. Environment Variables (optional):"
echo "   - PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512"
echo "   - CUDA_MODULE_LOADING=LAZY"
echo ""
echo "📝 Test Input Examples:"
echo "======================"
echo "Basic test (test_input.json):"
cat test_input.json
echo ""
echo "Advanced test with ADetailer + Upscaling (test_input_advanced.json):"
cat test_input_advanced.json
echo ""
echo "🚀 Your DreamFast serverless worker is ready for deployment!"
echo "   Visit: https://runpod.io/console/serverless"
