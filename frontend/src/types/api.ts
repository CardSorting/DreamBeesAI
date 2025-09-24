// API Types for DreamFast Diffusion Backend

export interface ApiResponse<T = any> {
  success: boolean
  error?: string
  data?: T
}

export interface ImageGenerationRequest {
  prompt: string
  negative_prompt?: string
  width: number
  height: number
  num_inference_steps: number
  guidance_scale: number
  seed?: number
  scheduler: string
  model_name?: string
  lora_scale?: number
  lora_model?: string
  lora_trigger_word?: string
  return_image: boolean
  return_metadata: boolean
}

export interface ImageGenerationResponse {
  success: boolean
  image_data?: string
  metadata?: GenerationMetadata
  error?: string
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
  waifu2x_enhancement?: Waifu2xEnhancement
  parameters: ImageGenerationRequest
}

export interface Waifu2xEnhancement {
  method: string
  processing_time: number
  enhancement_applied: boolean
  processor_type?: string
  reason?: string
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

export interface Waifu2xRequest {
  image_data: string
  method: string
  noise_level: number
  scale: number
  style: string
  tta: boolean
}

export interface Waifu2xResponse {
  success: boolean
  image_data: string
  metadata: Waifu2xEnhancement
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
}

export interface EnhancementFormData {
  image_file: File | null
  method: string
  noise_level: number
  scale: number
  style: string
  tta: boolean
}
