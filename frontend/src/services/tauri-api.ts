import { invoke } from '@tauri-apps/api/core'
import {
  ModelsResponse,
  ModelSwitchRequest,
  ModelSwitchResponse,
  ModelLoadResponse,
  SystemStatus,
  HealthCheck,
  ModelInfo,
} from '../types/api'

// Session management types
export interface SessionRequest {
  session_id?: string
  user_data?: Record<string, any>
}

export interface SessionResponse {
  success: boolean
  session_id: string
  session_uuid?: string
  session_name?: string
  session_description?: string
  user_data?: Record<string, any>
  message?: string
  error?: string
}

export interface PreferenceRequest {
  key: string
  value: string
}

export interface PreferenceResponse {
  success: boolean
  preferences?: Record<string, string>
  message?: string
  error?: string
}

export interface HistoryResponse {
  success: boolean
  history?: Array<{
    id?: number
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
    image_path?: string
    metadata?: Record<string, any>
    created_at: string
  }>
  count?: number
  error?: string
}

// Model upload types
export interface ModelUploadResponse {
  success: boolean
  message?: string
  model_name?: string
  model_path?: string
  model_type?: string
  file_size?: number
  error?: string
}

export interface ModelDeleteResponse {
  success: boolean
  message?: string
  deleted_path?: string
  error?: string
}

// Gallery types
export interface GalleryImage {
  id: string
  filename: string
  path: string
  size: number
  created_at: string
  metadata?: Record<string, any>
}

export interface ImageMetadata {
  id: string
  filename: string
  path: string
  size: number
  created_at: string
  prompt?: string
  negative_prompt?: string
  model_name?: string
  lora_models?: string[]
  steps?: number
  guidance_scale?: number
  seed?: number
  width?: number
  height?: number
  sampler?: string
  scheduler?: string
}

// Tauri API Response wrapper
interface TauriApiResponse<T> {
  success: boolean
  data?: T
  error?: string
}

// Tauri API Service Class
export class DreamBeesArtTauriAPI {
  // Health and Status
  static async getHealth(): Promise<HealthCheck> {
    console.log('🚀 Tauri Command: health_check')
    const response = await invoke<TauriApiResponse<HealthCheck>>('health_check')
    
    if (!response.success) {
      throw new Error(response.error || 'Health check failed')
    }
    
    return response.data!
  }

  static async getStatus(): Promise<SystemStatus> {
    console.log('🚀 Tauri Command: get_system_status')
    const response = await invoke<TauriApiResponse<SystemStatus>>('get_system_status')
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get system status')
    }
    
    return response.data!
  }

  // Model Management
  static async getModels(): Promise<ModelsResponse> {
    console.log('🚀 Tauri Command: get_models')
    const response = await invoke<TauriApiResponse<ModelsResponse>>('get_models')
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get models')
    }
    
    return response.data!
  }

  static async getModelInfo(modelName: string): Promise<ModelInfo> {
    console.log('🚀 Tauri Command: get_model_info', { modelName })
    const response = await invoke<TauriApiResponse<ModelInfo>>('get_model_info', { modelName })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get model info')
    }
    
    return response.data!
  }

  static async getLoRAModels(): Promise<{
    success: boolean
    lora_models: Record<string, any>
    lora_count: number
    message?: string
  }> {
    console.log('🚀 Tauri Command: get_lora_models')
    const response = await invoke<TauriApiResponse<{
      success: boolean
      lora_models: Record<string, any>
      lora_count: number
      message?: string
    }>>('get_lora_models')
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get LoRA models')
    }
    
    return response.data!
  }

  static async switchModel(request: ModelSwitchRequest): Promise<ModelSwitchResponse> {
    console.log('🚀 Tauri Command: switch_model', request)
    const response = await invoke<TauriApiResponse<ModelSwitchResponse>>('switch_model', { request })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to switch model')
    }
    
    return response.data!
  }

  static async loadModel(modelName?: string): Promise<ModelLoadResponse> {
    console.log('🚀 Tauri Command: load_model', { modelName })
    const response = await invoke<TauriApiResponse<ModelLoadResponse>>('load_model', { modelName })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to load model')
    }
    
    return response.data!
  }

  // Model Upload Methods
  static async uploadModel(
    filePath: string, 
    modelType: string
  ): Promise<ModelUploadResponse> {
    console.log('🚀 Tauri Command: upload_model', { filePath, modelType })
    const response = await invoke<TauriApiResponse<ModelUploadResponse>>('upload_model', { 
      filePath, 
      modelType 
    })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to upload model')
    }
    
    return response.data!
  }

  static async deleteModel(modelName: string): Promise<ModelDeleteResponse> {
    console.log('🚀 Tauri Command: delete_model', { modelName })
    const response = await invoke<TauriApiResponse<ModelDeleteResponse>>('delete_model', { modelName })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to delete model')
    }
    
    return response.data!
  }

  // OpenAI-style Image Generation
  static async generateImage(request: {
    model: string
    prompt: string
    n?: number
    size?: string
    response_format?: 'url' | 'b64_json'
    quality?: 'standard' | 'hd'
    style?: 'vivid' | 'natural'
    user?: string
    negative_prompt?: string
    num_inference_steps?: number
    guidance_scale?: number
    seed?: number
    scheduler?: string
    lora_scale?: number
    additional_lora_model?: string
    additional_lora_scale?: number
  }): Promise<{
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
    metadata?: Record<string, any>
  }> {
    console.log('🚀 Tauri Command: generate_image', request)
    const response = await invoke<TauriApiResponse<{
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
      metadata?: Record<string, any>
    }>>('generate_image', { request })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to generate image')
    }
    
    return response.data!
  }

  // Async task submission methods
  static async submitGenerationTask(request: {
    model: string
    prompt: string
    n?: number
    size?: string
    response_format?: 'url' | 'b64_json'
    quality?: 'standard' | 'hd'
    style?: 'vivid' | 'natural'
    user?: string
    negative_prompt?: string
    num_inference_steps?: number
    guidance_scale?: number
    seed?: number
    scheduler?: string
    lora_scale?: number
    additional_lora_model?: string
    additional_lora_scale?: number
  }): Promise<{
    task_id: string
    status: string
    message: string
    estimated_duration: string
  }> {
    console.log('🚀 Tauri Command: submit_generation_task', request)
    const response = await invoke<TauriApiResponse<{
      task_id: string
      status: string
      message: string
      estimated_duration: string
    }>>('submit_generation_task', { request })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to submit generation task')
    }
    
    return response.data!
  }

  static async getTaskStatus(taskId: string): Promise<{
    task_id: string
    state: string
    result?: any
    info?: any
    progress?: number
    message?: string
  }> {
    console.log('🚀 Tauri Command: get_task_status', { taskId })
    const response = await invoke<TauriApiResponse<{
      task_id: string
      state: string
      result?: any
      info?: any
      progress?: number
      message?: string
    }>>('get_task_status', { taskId })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get task status')
    }
    
    return response.data!
  }

  static async getQueueStats(): Promise<{
    active_tasks: number
    pending_tasks: number
    total_queued: number
    queue_healthy: boolean
  }> {
    console.log('🚀 Tauri Command: get_queue_stats')
    const response = await invoke<TauriApiResponse<{
      active_tasks: number
      pending_tasks: number
      total_queued: number
      queue_healthy: boolean
    }>>('get_queue_stats')
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get queue stats')
    }
    
    return response.data!
  }

  // Utility Methods
  static async cleanup(): Promise<void> {
    console.log('🚀 Tauri Command: cleanup_resources')
    const response = await invoke<TauriApiResponse<null>>('cleanup_resources')
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to cleanup resources')
    }
  }

  // Helper method to save image
  static async saveImage(base64Data: string, filename: string = 'generated_image.png'): Promise<{ success: boolean; url?: string; error?: string }> {
    console.log('🚀 Tauri Command: save_image', { filename })
    const response = await invoke<TauriApiResponse<{ success: boolean; url?: string; error?: string }>>('save_image', { 
      base64Data, 
      filename 
    })
    
    if (!response.success) {
      return { success: false, error: response.error || 'Failed to save image' }
    }
    
    return response.data!
  }

  // Helper method to create image URL from base64
  static createImageUrl(base64Data: string): string {
    return `data:image/png;base64,${base64Data}`
  }

  // Helper method to get list of saved images
  static async getSavedImages(): Promise<{ success: boolean; images?: GalleryImage[]; error?: string }> {
    console.log('🚀 Tauri Command: get_gallery_images')
    const response = await invoke<TauriApiResponse<GalleryImage[]>>('get_gallery_images')
    
    if (!response.success) {
      return { success: false, error: response.error || 'Failed to load gallery images' }
    }
    
    return { success: true, images: response.data! }
  }

  // Session Management Methods
  static async createSession(userData?: Record<string, any>): Promise<SessionResponse> {
    console.log('🚀 Tauri Command: create_session', { userData })
    const response = await invoke<TauriApiResponse<SessionResponse>>('create_session', { userData })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to create session')
    }
    
    return response.data!
  }

  static async getSession(sessionId: string): Promise<SessionResponse> {
    console.log('🚀 Tauri Command: get_session', { sessionId })
    const response = await invoke<TauriApiResponse<SessionResponse>>('get_session', { sessionId })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get session')
    }
    
    return response.data!
  }

  static async updateSession(sessionId: string, userData: Record<string, any>): Promise<SessionResponse> {
    console.log('🚀 Tauri Command: update_session', { sessionId, userData })
    const response = await invoke<TauriApiResponse<SessionResponse>>('update_session', { sessionId, userData })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to update session')
    }
    
    return response.data!
  }

  static async deleteSession(sessionId: string): Promise<SessionResponse> {
    console.log('🚀 Tauri Command: delete_session', { sessionId })
    const response = await invoke<TauriApiResponse<SessionResponse>>('delete_session', { sessionId })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to delete session')
    }
    
    return response.data!
  }

  static async getSessionHistory(sessionId: string, limit: number = 50): Promise<HistoryResponse> {
    console.log('🚀 Tauri Command: get_session_history', { sessionId, limit })
    const response = await invoke<TauriApiResponse<HistoryResponse>>('get_session_history', { sessionId, limit })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get session history')
    }
    
    return response.data!
  }

  static async setPreference(sessionId: string, key: string, value: string): Promise<PreferenceResponse> {
    console.log('🚀 Tauri Command: set_preference', { sessionId, key, value })
    const response = await invoke<TauriApiResponse<PreferenceResponse>>('set_preference', { sessionId, key, value })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to set preference')
    }
    
    return response.data!
  }

  static async getPreferences(sessionId: string): Promise<PreferenceResponse> {
    console.log('🚀 Tauri Command: get_preferences', { sessionId })
    const response = await invoke<TauriApiResponse<PreferenceResponse>>('get_preferences', { sessionId })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get preferences')
    }
    
    return response.data!
  }

  static async getPreference(sessionId: string, key: string): Promise<PreferenceResponse> {
    console.log('🚀 Tauri Command: get_preference', { sessionId, key })
    const response = await invoke<TauriApiResponse<PreferenceResponse>>('get_preference', { sessionId, key })
    
    if (!response.success) {
      throw new Error(response.error || 'Failed to get preference')
    }
    
    return response.data!
  }

  // Gallery Methods
  static async getImageMetadata(imageId: string): Promise<{ success: boolean; record?: ImageMetadata; error?: string }> {
    console.log('🚀 Tauri Command: get_image_metadata', { imageId })
    const response = await invoke<TauriApiResponse<ImageMetadata>>('get_image_metadata', { imageId })
    
    if (!response.success) {
      return { success: false, error: response.error || 'Failed to load image metadata' }
    }
    
    return { success: true, record: response.data! }
  }

  static async deleteImage(imageId: string): Promise<{ success: boolean; message?: string; error?: string }> {
    console.log('🚀 Tauri Command: delete_image', { imageId })
    const response = await invoke<TauriApiResponse<{ success: boolean; message?: string; error?: string }>>('delete_image', { imageId })
    
    if (!response.success) {
      return { success: false, error: response.error || 'Failed to delete image' }
    }
    
    return response.data!
  }
}

export default DreamBeesArtTauriAPI
