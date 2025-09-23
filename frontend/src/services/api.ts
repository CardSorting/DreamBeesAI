import axios, { AxiosResponse } from 'axios'
import {
  ImageGenerationRequest,
  ImageGenerationResponse,
  ModelsResponse,
  ModelSwitchRequest,
  ModelSwitchResponse,
  ModelLoadResponse,
  Waifu2xRequest,
  Waifu2xResponse,
  SystemStatus,
  HealthCheck,
  ModelInfo,
} from '../types/api'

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

  // Image Generation
  static async generateImage(request: ImageGenerationRequest): Promise<ImageGenerationResponse> {
    const response = await api.post<ImageGenerationResponse>('/generate', request)
    return response.data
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

  // Image Enhancement
  static async enhanceImage(request: Waifu2xRequest): Promise<Waifu2xResponse> {
    const response = await api.post<Waifu2xResponse>('/enhance', request)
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

  // Helper method to create image URL from base64
  static createImageUrl(base64Data: string): string {
    return `data:image/png;base64,${base64Data}`
  }
}

export default DreamFastAPI
