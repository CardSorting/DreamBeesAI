# DreamFast RunPod Serverless Worker
# Optimized Docker image for SDXL pipeline with GPU support
FROM nvidia/cuda:11.8-devel-ubuntu22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV CUDA_HOME=/usr/local/cuda
ENV PATH=${CUDA_HOME}/bin:${PATH}
ENV LD_LIBRARY_PATH=${CUDA_HOME}/lib64:${LD_LIBRARY_PATH}

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3.10-dev \
    python3-pip \
    python3.10-venv \
    git \
    wget \
    curl \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgoogle-perftools4 \
    libtcmalloc-minimal4 \
    ffmpeg \
    libsm6 \
    libxext6 \
    libfontconfig1 \
    libxrender1 \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

# Create symbolic link for python
RUN ln -sf /usr/bin/python3.10 /usr/bin/python

# Upgrade pip and install wheel
RUN python -m pip install --upgrade pip setuptools wheel

# Copy requirements file
COPY requirements.txt /app/

# Install PyTorch with CUDA support first (specific versions for stability)
RUN pip install torch==2.1.0 torchvision==0.16.0 torchaudio==2.1.0 --index-url https://download.pytorch.org/whl/cu118

# Install other Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create directories for models and cache first
RUN mkdir -p /app/model /app/cache /app/temp /app/model/NOOBAIXL /app/model/NOOBAIXL/LoRA /app/model/sd15 /app/model/VPRED

# Copy requirements and install dependencies first (for better Docker layer caching)
# This is already done above, so we continue with application code

# Copy application code
COPY . /app/

# Set permissions
RUN chmod +x /app/runpod_handler.py

# Verify model files are present and log their sizes
RUN echo "=== DreamFast Model Inventory ===" && \
    echo "NOOBAIXL Models:" && \
    find /app/model/NOOBAIXL -name "*.safetensors" -exec ls -lh {} \; 2>/dev/null || echo "No NOOBAIXL models found" && \
    echo "SD1.5 Models:" && \
    find /app/model/sd15 -name "*.safetensors" -exec ls -lh {} \; 2>/dev/null || echo "No SD1.5 models found" && \
    echo "V-pred Models:" && \
    find /app/model/VPRED -name "*.safetensors" -exec ls -lh {} \; 2>/dev/null || echo "No V-pred models found" && \
    echo "LoRA Models:" && \
    find /app/model -name "*.safetensors" -path "*/LoRA/*" -exec ls -lh {} \; 2>/dev/null || echo "No LoRA models found" && \
    echo "Total Model Directory Size:" && \
    du -sh /app/model 2>/dev/null || echo "Could not calculate size" && \
    echo "Available Models Summary:" && \
    echo "- DreamAni.safetensors: $([ -f /app/model/NOOBAIXL/DreamAni.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- DreamDestiny.safetensors: $([ -f /app/model/NOOBAIXL/DreamDestiny.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- DreamFur.safetensors: $([ -f /app/model/NOOBAIXL/DreamFur.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- DreamWeb.safetensors: $([ -f /app/model/NOOBAIXL/DreamWeb.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- GALDoll.safetensors: $([ -f /app/model/sd15/GALDoll.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- GALFreak.safetensors: $([ -f /app/model/sd15/GALFreak.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- DreamVisor.safetensors: $([ -f /app/model/VPRED/DreamVisor.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "- add-detail-xl.safetensors: $([ -f /app/model/NOOBAIXL/LoRA/add-detail-xl.safetensors ] && echo 'Present' || echo 'Missing')" && \
    echo "=================================="

# Pre-download base diffusers models to cache (optional - comment out to reduce image size)
# RUN python -c "from diffusers import StableDiffusionXLPipeline; StableDiffusionXLPipeline.from_pretrained('stabilityai/stable-diffusion-xl-base-1.0', torch_dtype=torch.float16, use_safetensors=True)"

# Optimize model file permissions and create model registry
RUN find /app/model -name "*.safetensors" -exec chmod 644 {} \; && \
    chmod +x /app/create_model_registry.py && \
    python3 /app/create_model_registry.py

# Set environment variables for optimal performance
ENV PYTORCH_CUDA_ALLOC_CONF=max_split_size_mb:512
ENV CUDA_LAUNCH_BLOCKING=0
ENV TORCH_CUDNN_V8_API_ENABLED=1
ENV CUDA_MODULE_LOADING=LAZY

# Memory optimization
ENV MALLOC_MMAP_THRESHOLD_=131072
ENV MALLOC_TRIM_THRESHOLD_=131072
ENV MALLOC_TOP_PAD_=131072

# Configure Python path
ENV PYTHONPATH=/app:$PYTHONPATH

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=60s --retries=3 \
    CMD python -c "import torch; print('CUDA available:', torch.cuda.is_available())"

# Start the RunPod handler
CMD ["python", "-u", "runpod_handler.py"]
