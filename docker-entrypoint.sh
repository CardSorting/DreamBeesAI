#!/bin/bash
# DreamFast Docker Entry Point Script
# Provides flexible container startup options

set -e

# Function to display usage
show_usage() {
    echo "DreamFast - Optimized SDXL Streaming Pipeline"
    echo "=============================================="
    echo ""
    echo "Usage: docker run dreamfast [COMMAND] [OPTIONS]"
    echo ""
    echo "Commands:"
    echo "  production    Run the production pipeline"
    echo "  test          Run performance tests"
    echo "  streaming     Run optimized streaming test"
    echo "  adetailer     Run ADetailer integration test"
    echo "  waifu2x       Run Waifu2x upscaling test"
    echo "  shell         Start interactive shell"
    echo "  help          Show this help message"
    echo ""
    echo "Examples:"
    echo "  docker run dreamfast production --model model/animagineXL40_v4Opt.safetensors"
    echo "  docker run dreamfast test"
    echo "  docker run dreamfast streaming"
    echo "  docker run dreamfast shell"
    echo ""
    echo "Environment Variables:"
    echo "  TORCH_HOME                 - PyTorch cache directory (default: /app/cache/torch)"
    echo "  TRANSFORMERS_CACHE         - Transformers cache directory (default: /app/cache/transformers)"
    echo "  HF_HOME                    - Hugging Face cache directory (default: /app/cache/huggingface)"
    echo "  CUDA_VISIBLE_DEVICES       - GPU device selection (default: 0)"
    echo ""
}

# Function to check if model files exist
check_models() {
    if [ ! -d "/app/model" ] || [ -z "$(ls -A /app/model 2>/dev/null)" ]; then
        echo "Warning: No model files found in /app/model/"
        echo "Please mount your model directory with: -v /path/to/models:/app/model"
        echo ""
    fi
}

# Function to create necessary directories
setup_directories() {
    mkdir -p /app/outputs
    mkdir -p /app/test_outputs
    mkdir -p /app/cache/torch
    mkdir -p /app/cache/transformers
    mkdir -p /app/cache/huggingface
}

# Function to display system info
show_system_info() {
    echo "System Information:"
    echo "==================="
    echo "Python version: $(python --version)"
    echo "PyTorch version: $(python -c 'import torch; print(torch.__version__)' 2>/dev/null || echo 'Not available')"
    echo "CUDA available: $(python -c 'import torch; print(torch.cuda.is_available())' 2>/dev/null || echo 'Unknown')"
    echo "GPU count: $(python -c 'import torch; print(torch.cuda.device_count())' 2>/dev/null || echo '0')"
    echo "Available memory: $(free -h | grep '^Mem:' | awk '{print $7}' || echo 'Unknown')"
    echo "CPU cores: $(nproc)"
    echo ""
}

# Main script logic
main() {
    setup_directories
    
    case "${1:-help}" in
        production)
            echo "Starting DreamFast Production Pipeline..."
            check_models
            shift
            exec python production_pipeline.py "$@"
            ;;
        
        test)
            echo "Running DreamFast Performance Tests..."
            show_system_info
            exec python test_optimized_streaming.py
            ;;
        
        streaming)
            echo "Running Optimized Streaming Test..."
            show_system_info
            exec python test_optimized_streaming.py
            ;;
        
        adetailer)
            echo "Running ADetailer Integration Test..."
            show_system_info
            exec python test_adetailer_integration.py
            ;;
        
        waifu2x)
            echo "Running Waifu2x Test..."
            show_system_info
            if [ -f "test_modern_waifu2x.py" ]; then
                exec python test_modern_waifu2x.py
            elif [ -f "test_python_waifu2x.py" ]; then
                exec python test_python_waifu2x.py
            else
                echo "No Waifu2x test files found"
                exit 1
            fi
            ;;
        
        shell|bash)
            echo "Starting interactive shell..."
            show_system_info
            exec /bin/bash
            ;;
        
        help|--help|-h)
            show_usage
            ;;
        
        *)
            # If it's a Python file, run it directly
            if [[ "$1" == *.py ]]; then
                echo "Running Python script: $1"
                exec python "$@"
            else
                echo "Unknown command: $1"
                echo ""
                show_usage
                exit 1
            fi
            ;;
    esac
}

# Run main function with all arguments
main "$@"
