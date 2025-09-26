// API Types for DreamBeesArt Diffusion Backend

export interface ApiResponse<T = any> {
  success: boolean
  error?: string
  data?: T
}

// OpenAI-compatible Image Generation Types
export interface ImageGenerationRequest {
  model: string
  prompt: string
  n?: number
  size?: string
  response_format?: 'url' | 'b64_json'
  quality?: 'standard' | 'hd'
  style?: 'vivid' | 'natural'
  user?: string
  // DreamBeesArt-specific extensions
  negative_prompt?: string
  num_inference_steps?: number
  guidance_scale?: number
  seed?: number
  scheduler?: string
  lora_scale?: number
  additional_lora_model?: string
  additional_lora_scale?: number
}

export interface ImageGenerationResponse {
  created: number
  data: Array<{
    url?: string
    b64_json?: string
    revised_prompt?: string
  }>
  usage?: {
    prompt_tokens: number
    completion_tokens: number
    total_tokens: number
  }
  metadata?: GenerationMetadata
}

export interface GenerationMetadata {
  inference_time: number
  waifu2x_time: number
  total_time: number
  memory_usage_mb: number
  peak_memory_mb: number
  seed_used: number
  actual_dimensions: {
    width: number
    height: number
  }
  parameters: ImageGenerationRequest
  adaptive_config?: AdaptiveConfig
}

export interface AdaptiveConfig {
  vram_info: {
    total_gb: number
    available_gb: number
    device_name: string
    compute_capability?: string
    is_cuda_available: boolean
    low_vram_threshold: number
    ultra_low_vram_threshold: number
    memory_bandwidth_gb_s: number
  }
  adaptive_config: {
    enable_cpu_offload: boolean
    enable_attention_slicing: boolean
    enable_xformers: boolean
    enable_memory_efficient_attention: boolean
    enable_sequential_cpu_offload: boolean
    enable_model_cpu_offload: boolean
    enable_vae_slicing: boolean
    enable_vae_tiling: boolean
    max_batch_size: number
    preferred_model_architecture: string
    memory_optimization_level: string
    recommended_resolution: {
      width: number
      height: number
    }
    recommended_steps: number
    recommended_cfg: number
  }
  recommended_settings: {
    resolution: {
      width: number
      height: number
    }
    steps: number
    cfg_scale: number
    max_batch_size: number
    preferred_architecture: string
  }
  optimization_level: string
  low_vram_mode: boolean
}


export interface ModelInfo {
  name: string
  path: string
  size_gb: number
  architecture: string
  is_fallback: boolean
  is_favorite?: boolean
  recommended_resolutions: Resolution[]
  recommended_cfg: {
    min: number
    max: number
    default: number
  }
  recommended_steps: {
    min: number
    max: number
    default: number
  }
  recommended_samplers: string[]
  prediction_type?: string
  default_prompts?: {
    positive: string
    negative: string
  }
}

export interface Resolution {
  label: string
  width: number
  height: number
}

export interface ModelsResponse {
  success: boolean
  models: Record<string, ModelInfo>
  model_count: number
  architectures: string[]
}

export interface ModelSwitchRequest {
  model_name: string
}

export interface ModelSwitchResponse {
  success: boolean
  message: string
  result: {
    status: string
    model: string
    model_path: string
    architecture: string
  }
}

export interface ModelLoadResponse {
  success: boolean
  message: string
  result: {
    status: string
    loading_time?: number
    memory_usage_mb?: number
    peak_memory_mb?: number
    model_size_gb?: number
    model_name?: string
    device?: string
    optimizations_applied?: string[]
  }
}


export interface SystemStatus {
  success: boolean
  pipeline_loaded: boolean
  current_model?: string
  fallback_model?: string
  available_models: string[]
  memory_usage_mb: number
  device: string
  waifu2x_enabled: boolean
  waifu2x_processor_type?: string
  lora_loaded: boolean
  uptime_seconds: number
  stats: {
    model_loading_time: number
    inference_time: number
    waifu2x_time: number
    total_time: number
    memory_usage_mb: number
    peak_memory_mb: number
  }
}

export interface QueueStatusResponse {
  active_tasks: number
  pending_tasks: number
  total_queued: number
  queue_healthy: boolean
}

export interface HealthCheck {
  status: string
  pipeline_loaded: boolean
  current_model?: string
  memory_usage_mb: number
  available_models: number
  device: string
  uptime_seconds: number
}

export interface StreamingProgress {
  status: 'starting' | 'inference_complete' | 'waifu2x_complete' | 'complete' | 'error'
  message?: string
  success?: boolean
  image_data?: string
  metadata?: GenerationMetadata
  saved_image_url?: string
  error?: string
}

// UI State Types
export interface GenerationState {
  isGenerating: boolean
  progress: number
  currentStep: string
  error: string | null
  result: ImageGenerationResponse | null
}

export interface ModelState {
  availableModels: ModelInfo[]
  currentModel: ModelInfo | null
  isLoading: boolean
  error: string | null
}

export interface SystemState {
  status: SystemStatus | null
  health: HealthCheck | null
  isLoading: boolean
  error: string | null
}

// Form Types
export interface LoRAModel {
  name: string
  path: string
  trigger_word: string
  description?: string
  is_favorite?: boolean
  scale_range?: {
    min: number
    max: number
    default: number
  }
}

export interface GenerationFormData {
  prompt: string
  negative_prompt: string
  width: number
  height: number
  num_inference_steps: number
  guidance_scale: number
  seed: string
  scheduler: string
  model_name: string
  lora_scale: string
  additional_lora_model?: string
  additional_lora_scale: string
  // OpenAI-compatible fields
  n?: number
  size?: string
  response_format?: 'url' | 'b64_json'
  quality?: 'standard' | 'hd'
  style?: 'vivid' | 'natural'
  user?: string
}

