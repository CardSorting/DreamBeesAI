# Methodology

## 3.1 Experimental Setup

### 3.1.1 Model Architecture

Our experiments focus on Stable Diffusion XL (SDXL), a state-of-the-art text-to-image diffusion model with the following key components:

- **UNet**: 2.6B parameter denoising network with cross-attention mechanisms
- **VAE**: Variational Autoencoder for latent space encoding/decoding
- **Text Encoders**: Dual CLIP encoders (CLIP-L and CLIP-G) for text conditioning
- **Scheduler**: DDIM scheduler for denoising process

### 3.1.2 Hardware and Software Environment

- **Hardware**: Apple Silicon (M-series) with unified memory architecture
- **Software**: Python 3.9+, PyTorch 2.0+, Diffusers library
- **Memory**: 32GB unified memory for model loading and processing

### 3.1.3 Baseline Model

The original uncompressed SDXL model serves as our baseline, with the following characteristics:
- **Total Size**: 6.6GB
- **Precision**: Float16 weights
- **Architecture**: Standard SDXL implementation from Hugging Face Diffusers

## 3.2 Compression Pipeline

### 3.2.1 Quantization Strategy

We implement INT8 symmetric quantization with the following parameters:

```python
# Quantization formula
scale = max_abs / 127.0
quantized = torch.round(weight / scale + 63.5).clamp(0, 127).to(torch.uint8)
```

**Key Features:**
- Symmetric quantization with zero-point at 63.5
- Range mapping to [0, 127] for uint8 storage
- No scale factor storage (estimated during dequantization)

### 3.2.2 Pruning Configuration

Structured pruning is applied with the following specifications:
- **Sparsity Level**: 30% (160M parameters pruned)
- **Pruning Method**: Magnitude-based with zero preservation
- **Target Layers**: All linear and convolutional layers

### 3.2.3 Compression Pipeline Architecture

Our compression pipeline consists of multiple asynchronous workers:

1. **Model Streamer**: Handles model loading and tensor extraction
2. **Quantization Worker**: Applies INT8 quantization to model weights
3. **Pruning Worker**: Implements structured pruning with sparsity control
4. **Saving Worker**: Manages compressed model serialization
5. **Validation Worker**: Performs integrity checks and quality assessment

## 3.3 Experimental Design

### 3.3.1 Compression Variants

We test multiple compression configurations:

1. **Full Aggressive Compression**: 30% pruning + INT8 quantization
2. **Selective Compression**: Critical layer preservation + aggressive compression elsewhere
3. **Progressive Compression**: Gradual precision reduction with quality monitoring

### 3.3.2 Evaluation Metrics

#### 3.3.2.1 Compression Metrics
- **Size Reduction**: (Original Size - Compressed Size) / Original Size
- **Parameter Reduction**: Count of pruned parameters
- **Precision Distribution**: Analysis of quantized vs. preserved layers

#### 3.3.2.2 Quality Metrics
- **Image Statistics**: Mean, standard deviation, dynamic range
- **Text Conditioning Strength**: Cross-attention response analysis
- **Prompt Following**: Qualitative assessment of generated content
- **Numerical Stability**: Analysis of weight distributions and overflow detection

### 3.3.3 Test Cases

#### 3.3.3.1 Basic Generation Tests
- Random noise input with minimal conditioning
- Standard denoising process (6-20 steps)
- VAE decoding quality assessment

#### 3.3.3.2 Text Conditioning Tests
- Simple prompts: "a red car", "a blue house"
- Complex prompts: "a detailed landscape with mountains and trees"
- Negative prompts: "blurry, low quality, distorted"

#### 3.3.3.3 Component Isolation Tests
- UNet-only testing with fixed VAE
- VAE-only testing with fixed UNet
- Text encoder analysis with fixed UNet/VAE

## 3.4 Diagnostic Methodology

### 3.4.1 Corruption Detection

We implement systematic corruption detection through:

1. **Weight Distribution Analysis**: Statistical analysis of quantized vs. original weights
2. **Numerical Overflow Detection**: Identification of values exceeding expected ranges
3. **Component Response Testing**: Individual component functionality assessment
4. **Cross-Attention Analysis**: Text conditioning strength measurement

### 3.4.2 Smart Dequantization

For models without stored scale factors, we implement smart dequantization:

```python
def smart_dequantize_tensor(tensor, key=""):
    if tensor.dtype != torch.uint8:
        return tensor
    
    # Layer-specific scale estimation
    if 'embeddings' in key:
        estimated_scale = 0.01
    elif 'layer_norm' in key:
        estimated_scale = 0.02
    elif 'conv' in key:
        estimated_scale = 0.05
    elif 'linear' in key:
        estimated_scale = 0.03
    else:
        estimated_scale = 0.02
    
    # Range-based adjustment
    max_quant = tensor.max().item()
    range_factor = max_quant / 127.0
    adjusted_scale = estimated_scale * range_factor
    
    # Dequantization
    dequantized = (tensor.float() - 63.5) * adjusted_scale
    return dequantized
```

### 3.4.3 Selective Layer Replacement

For corrupted models, we implement surgical layer replacement:

1. **Corruption Identification**: Systematic analysis of all model layers
2. **Critical Layer Mapping**: Identification of output and conditioning-sensitive layers
3. **Original Weight Recovery**: Extraction of uncompressed weights for replacement
4. **Integrity Verification**: Post-replacement functionality testing

## 3.5 Implementation Details

### 3.5.1 Model Loading and Processing

```python
# Custom model loading for compressed formats
def load_compressed_model(model_path):
    compressed_data = torch.load(model_path, map_location='cpu')
    tensors = compressed_data['tensors']
    metadata = compressed_data['metadata']
    
    # Smart dequantization
    processed_tensors = {}
    for key, tensor in tensors.items():
        processed_tensors[key] = smart_dequantize_tensor(tensor, key)
    
    return processed_tensors, metadata
```

### 3.5.2 Component Integration

We implement custom integration with the Diffusers library:

- **UNet Integration**: Custom weight mapping from compressed format to Diffusers structure
- **VAE Integration**: Channel adaptation and layer structure preservation
- **Text Encoder Integration**: Embedding extraction and conditioning preparation

### 3.5.3 Evaluation Pipeline

```python
# Comprehensive evaluation framework
def evaluate_compressed_model(model, test_cases):
    results = {}
    
    for test_case in test_cases:
        # Generation
        image = generate_image(model, test_case.prompt)
        
        # Analysis
        results[test_case.name] = {
            'image_stats': analyze_image_statistics(image),
            'conditioning_strength': measure_conditioning_strength(model, test_case.prompt),
            'prompt_following': assess_prompt_following(image, test_case.prompt)
        }
    
    return results
```

## 3.6 Statistical Analysis

### 3.6.1 Quantitative Measurements

- **Compression Ratio**: Precise measurement of size reduction
- **Quality Degradation**: Statistical analysis of image quality metrics
- **Conditioning Strength**: Quantitative measurement of text conditioning effectiveness

### 3.6.2 Comparative Analysis

- **Baseline Comparison**: Original vs. compressed model performance
- **Component Analysis**: Individual component contribution to overall quality
- **Trade-off Quantification**: Mathematical relationship between compression and quality

This methodology provides a comprehensive framework for analyzing compression effects on complex generative models, with particular emphasis on understanding the precision requirements for maintaining text conditioning capabilities.
