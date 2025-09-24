import axios, { AxiosResponse } from 'axios'
import {
  ImageGenerationRequest,
  ImageGenerationResponse,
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

// Task management types
export interface TaskSubmissionResponse {
  success: boolean
  task_id: string
  message: string
  queue_position?: number
  estimated_wait_time?: number
  error?: string
}

export interface TaskStatusResponse {
  success: boolean
  task_id: string
  status: string
  progress?: Record<string, any>
  result?: Record<string, any>
  error?: string
}

export interface QueueStatusResponse {
  success: boolean
  queue_stats?: Record<string, any>
  active_tasks?: Array<{
    task_id: string
    task_type: string
    status: string
    created_at: string
    started_at?: string
    completed_at?: string
    request_data?: Record<string, any>
    result_data?: Record<string, any>
    error_message?: string
  }>
  pending_tasks?: Array<{
    task_id: string
    task_type: string
    status: string
    created_at: string
    started_at?: string
    completed_at?: string
    request_data?: Record<string, any>
    result_data?: Record<string, any>
    error_message?: string
  }>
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

// Create axios instance with base configuration
const api = axios.create({
  baseURL: '/api',
  timeout: 300000, // 5 minutes for image generation
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`🚀 API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    console.error('❌ API Request Error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response: AxiosResponse) => {
    console.log(`✅ API Response: ${response.status} ${response.config.url}`)
    return response
  },
  (error) => {
    console.error('❌ API Response Error:', error)
    
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.error || error.response.data?.message || 'Server error'
      throw new Error(`HTTP ${error.response.status}: ${message}`)
    } else if (error.request) {
      // Request was made but no response received
      throw new Error('Network error: No response from server')
    } else {
      // Something else happened
      throw new Error(error.message || 'Unknown error')
    }
  }
)

// API Service Class
export class DreamFastAPI {
  // Health and Status
  static async getHealth(): Promise<HealthCheck> {
    const response = await api.get<HealthCheck>('/health')
    return response.data
  }

  static async getStatus(): Promise<SystemStatus> {
    const response = await api.get<SystemStatus>('/status')
    return response.data
  }

  // Model Management
  static async getModels(): Promise<ModelsResponse> {
    const response = await api.get<ModelsResponse>('/models')
    return response.data
  }

  static async getModelInfo(modelName: string): Promise<ModelInfo> {
    const response = await api.get<ModelInfo>(`/models/${modelName}`)
    return response.data
  }

  static async switchModel(request: ModelSwitchRequest): Promise<ModelSwitchResponse> {
    const response = await api.post<ModelSwitchResponse>('/models/switch', request)
    return response.data
  }

  static async loadModel(modelName?: string): Promise<ModelLoadResponse> {
    const request = modelName ? { model_name: modelName } : {}
    const response = await api.post<ModelLoadResponse>('/models/load', request)
    return response.data
  }

  // Model Upload Methods
  static async uploadModel(
    file: File, 
    modelType: string,
    onProgress?: (progress: number) => void
  ): Promise<ModelUploadResponse> {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('model_type', modelType)

    const response = await api.post<ModelUploadResponse>('/models/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 600000, // 10 minutes for large model uploads
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onProgress(progress)
        }
      },
    })
    return response.data
  }

  static async deleteModel(modelName: string): Promise<ModelDeleteResponse> {
    const response = await api.delete<ModelDeleteResponse>(`/models/${modelName}`)
    return response.data
  }

  // Image Generation (Async Task Submission)
  static async submitGenerationTask(request: ImageGenerationRequest): Promise<TaskSubmissionResponse> {
    const response = await api.post<TaskSubmissionResponse>('/generate', request)
    return response.data
  }

  // Legacy synchronous generation (for backward compatibility)
  static async generateImage(request: ImageGenerationRequest): Promise<ImageGenerationResponse> {
    // Submit task and wait for completion
    const taskResponse = await this.submitGenerationTask(request)
    if (!taskResponse.success) {
      throw new Error(taskResponse.error || 'Failed to submit generation task')
    }

    // Poll for completion
    const taskId = taskResponse.task_id
    const maxWaitTime = 10 * 60 * 1000 // 10 minutes
    const pollInterval = 2000 // 2 seconds
    const startTime = Date.now()

    while (Date.now() - startTime < maxWaitTime) {
      const status = await this.getTaskStatus(taskId)
      
      if (status.status === 'success' && status.result) {
        return {
          success: true,
          image_data: status.result.image_data,
          metadata: status.result.metadata
        }
      } else if (status.status === 'failure') {
        throw new Error(status.error || 'Generation failed')
      }

      // Wait before next poll
      await new Promise(resolve => setTimeout(resolve, pollInterval))
    }

    throw new Error('Generation timeout')
  }

  // Streaming Generation
  static async generateImageStream(
    request: ImageGenerationRequest,
    onProgress: (progress: any) => void
  ): Promise<void> {
    const response = await fetch('/api/generate/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    })

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}: ${response.statusText}`)
    }

    const reader = response.body?.getReader()
    if (!reader) {
      throw new Error('Failed to get response reader')
    }

    const decoder = new TextDecoder()
    let buffer = ''

    try {
      while (true) {
        const { done, value } = await reader.read()
        
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              onProgress(data)
              
              if (data.status === 'complete' || data.status === 'error') {
                return
              }
            } catch (e) {
              console.warn('Failed to parse SSE data:', line)
            }
          }
        }
      }
    } finally {
      reader.releaseLock()
    }
  }


  // Task Management Methods
  static async getTaskStatus(taskId: string): Promise<TaskStatusResponse> {
    const response = await api.get<TaskStatusResponse>(`/task/${taskId}/status`)
    return response.data
  }

  static async getQueueStatus(): Promise<QueueStatusResponse> {
    const response = await api.get<QueueStatusResponse>('/queue/status')
    return response.data
  }

  static async getSessionTasks(sessionId: string, limit: number = 20): Promise<QueueStatusResponse> {
    const response = await api.get<QueueStatusResponse>(`/session/${sessionId}/tasks?limit=${limit}`)
    return response.data
  }

  // Utility Methods
  static async cleanup(): Promise<void> {
    await api.post('/cleanup')
  }

  // Helper method to convert file to base64
  static fileToBase64(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => {
        const result = reader.result as string
        // Remove data URL prefix
        const base64 = result.split(',')[1]
        resolve(base64)
      }
      reader.onerror = reject
      reader.readAsDataURL(file)
    })
  }

  // Helper method to download image from base64
  static downloadImage(base64Data: string, filename: string = 'generated_image.png'): void {
    const link = document.createElement('a')
    link.href = `data:image/png;base64,${base64Data}`
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  // Helper method to save image to public directory
  static async saveImageToPublic(base64Data: string, filename: string = 'generated_image.png'): Promise<{ success: boolean; url?: string; error?: string }> {
    try {
      console.log('💾 Saving image to gallery:', filename)
      console.log('📊 Base64 data length:', base64Data.length)
      console.log('📊 Base64 data preview:', base64Data.substring(0, 50) + '...')
      
      // Validate base64 data
      if (!base64Data || base64Data.length === 0) {
        throw new Error('No image data provided')
      }
      
      if (base64Data.length > 50 * 1024 * 1024) { // 50MB limit
        throw new Error('Image data too large (max 50MB)')
      }
      
      // Use direct axios call since this endpoint is not under /api prefix
      const response = await axios.post('/save-image', {
        image_data: base64Data,
        filename: filename
      }, {
        headers: {
          'Content-Type': 'application/json'
        },
        timeout: 30000 // 30 second timeout
      })
      
      console.log('✅ Save image response:', response.data)
      return { success: true, url: response.data.url }
    } catch (error) {
      console.error('❌ Failed to save image to public directory:', error)
      
      if (axios.isAxiosError(error)) {
        const status = error.response?.status
        const statusText = error.response?.statusText
        const responseData = error.response?.data
        
        console.error('📊 Error details:', {
          status,
          statusText,
          responseData,
          message: error.message
        })
        
        const errorMessage = `Save failed (${status} ${statusText}): ${responseData?.error || error.message}`
        return { success: false, error: errorMessage }
      } else {
        const errorMessage = error instanceof Error ? error.message : 'Failed to save image'
        return { success: false, error: errorMessage }
      }
    }
  }

  // Helper method to create image URL from base64
  static createImageUrl(base64Data: string): string {
    return `data:image/png;base64,${base64Data}`
  }

  // Helper method to get list of saved images
  static async getSavedImages(): Promise<{ success: boolean; images?: string[]; error?: string }> {
    try {
      console.log('🚀 Making API call to /gallery/images')
      // Use direct axios call since this endpoint is not under /api prefix
      const response = await axios.get('/gallery/images')
      console.log('📡 Gallery API response:', response.data)
      return { success: true, images: response.data.images }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to load gallery images'
      console.error('❌ Failed to load gallery images:', error)
      return { success: false, error: errorMessage }
    }
  }

  // Session Management Methods
  static async createSession(userData?: Record<string, any>): Promise<SessionResponse> {
    const response = await api.post<SessionResponse>('/session/create', {
      user_data: userData
    })
    return response.data
  }

  static async getSession(sessionId: string): Promise<SessionResponse> {
    const response = await api.get<SessionResponse>(`/session/${sessionId}`)
    return response.data
  }

  static async updateSession(sessionId: string, userData: Record<string, any>): Promise<SessionResponse> {
    const response = await api.put<SessionResponse>(`/session/${sessionId}`, {
      user_data: userData
    })
    return response.data
  }

  static async deleteSession(sessionId: string): Promise<SessionResponse> {
    const response = await api.delete<SessionResponse>(`/session/${sessionId}`)
    return response.data
  }

  static async getSessionHistory(sessionId: string, limit: number = 50): Promise<HistoryResponse> {
    const response = await api.get<HistoryResponse>(`/session/${sessionId}/history?limit=${limit}`)
    return response.data
  }

  static async setPreference(sessionId: string, key: string, value: string): Promise<PreferenceResponse> {
    const response = await api.post<PreferenceResponse>(`/session/${sessionId}/preferences`, {
      key,
      value
    })
    return response.data
  }

  static async getPreferences(sessionId: string): Promise<PreferenceResponse> {
    const response = await api.get<PreferenceResponse>(`/session/${sessionId}/preferences`)
    return response.data
  }

  static async getPreference(sessionId: string, key: string): Promise<PreferenceResponse> {
    const response = await api.get<PreferenceResponse>(`/session/${sessionId}/preferences/${key}`)
    return response.data
  }

  // Gallery Methods
  static async getImageMetadata(filename: string): Promise<{ success: boolean; record?: any; error?: string }> {
    try {
      const response = await api.get(`/gallery/image/${filename}/metadata`)
      return response.data
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to load image metadata'
      return { success: false, error: errorMessage }
    }
  }

  static async deleteImage(filename: string): Promise<{ success: boolean; message?: string; error?: string }> {
    try {
      // Use direct axios call since this endpoint is not under /api prefix
      const response = await axios.delete(`/gallery/image/${filename}`, {
        headers: {
          'Content-Type': 'application/json'
        }
      })
      return response.data
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to delete image'
      return { success: false, error: errorMessage }
    }
  }
}

export default DreamFastAPI
