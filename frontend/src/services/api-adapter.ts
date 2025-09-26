import DreamBeesArtAPI from './api'
import DreamBeesArtTauriAPI from './tauri-api'

// Check if we're running in Tauri environment
const isTauri = () => {
  return typeof window !== 'undefined' && (window as any).__TAURI__ !== undefined
}

// API Adapter that automatically switches between REST and Tauri APIs
export class DreamBeesArtAPIAdapter {
  private static get api() {
    return isTauri() ? DreamBeesArtTauriAPI : DreamBeesArtAPI
  }

  // Health and Status
  static async getHealth() {
    return this.api.getHealth()
  }

  static async getStatus() {
    return this.api.getStatus()
  }

  // Model Management
  static async getModels() {
    return this.api.getModels()
  }

  static async getModelInfo(modelName: string) {
    return this.api.getModelInfo(modelName)
  }

  static async getLoRAModels() {
    return this.api.getLoRAModels()
  }

  static async switchModel(request: any) {
    return this.api.switchModel(request)
  }

  static async loadModel(modelName?: string) {
    return this.api.loadModel(modelName)
  }

  // Model Upload Methods
  static async uploadModel(file: File | string, modelType: string, onProgress?: (progress: number) => void) {
    if (isTauri() && typeof file === 'string') {
      // Tauri API expects file path
      return (this.api as typeof DreamBeesArtTauriAPI).uploadModel(file, modelType)
    } else if (!isTauri() && file instanceof File) {
      // REST API expects File object
      return (this.api as typeof DreamBeesArtAPI).uploadModel(file, modelType, onProgress)
    } else {
      throw new Error('Invalid file parameter for current environment')
    }
  }

  static async deleteModel(modelName: string) {
    return this.api.deleteModel(modelName)
  }

  // Image Generation
  static async generateImage(request: any) {
    return this.api.generateImage(request)
  }

  static async submitGenerationTask(request: any) {
    return this.api.submitGenerationTask(request)
  }

  static async getTaskStatus(taskId: string) {
    return this.api.getTaskStatus(taskId)
  }

  static async getQueueStats() {
    return this.api.getQueueStats()
  }

  // Streaming Generation (REST API only)
  static async generateImageStream(request: any, onProgress: (progress: any) => void) {
    if (isTauri()) {
      throw new Error('Streaming generation not supported in Tauri environment')
    }
    return (this.api as typeof DreamBeesArtAPI).generateImageStream(request, onProgress)
  }

  // Utility Methods
  static async cleanup() {
    return this.api.cleanup()
  }

  // Helper methods
  static fileToBase64(file: File): Promise<string> {
    if (isTauri()) {
      throw new Error('fileToBase64 not supported in Tauri environment')
    }
    return (this.api as typeof DreamBeesArtAPI).fileToBase64(file)
  }

  static downloadImage(base64Data: string, filename?: string) {
    if (isTauri()) {
      throw new Error('downloadImage not supported in Tauri environment')
    }
    return (this.api as typeof DreamBeesArtAPI).downloadImage(base64Data, filename)
  }

  static async saveImageToPublic(base64Data: string, filename?: string) {
    if (isTauri()) {
      return (this.api as typeof DreamBeesArtTauriAPI).saveImage(base64Data, filename)
    } else {
      return (this.api as typeof DreamBeesArtAPI).saveImageToPublic(base64Data, filename)
    }
  }

  static createImageUrl(base64Data: string) {
    return this.api.createImageUrl(base64Data)
  }

  static async getSavedImages() {
    return this.api.getSavedImages()
  }

  // Session Management
  static async createSession(userData?: Record<string, any>) {
    return this.api.createSession(userData)
  }

  static async getSession(sessionId: string) {
    return this.api.getSession(sessionId)
  }

  static async updateSession(sessionId: string, userData: Record<string, any>) {
    return this.api.updateSession(sessionId, userData)
  }

  static async deleteSession(sessionId: string) {
    return this.api.deleteSession(sessionId)
  }

  static async getSessionHistory(sessionId: string, limit?: number) {
    return this.api.getSessionHistory(sessionId, limit)
  }

  static async setPreference(sessionId: string, key: string, value: string) {
    return this.api.setPreference(sessionId, key, value)
  }

  static async getPreferences(sessionId: string) {
    return this.api.getPreferences(sessionId)
  }

  static async getPreference(sessionId: string, key: string) {
    return this.api.getPreference(sessionId, key)
  }

  // Gallery Methods
  static async getImageMetadata(filename: string) {
    return this.api.getImageMetadata(filename)
  }

  static async deleteImage(filename: string) {
    return this.api.deleteImage(filename)
  }
}

export default DreamBeesArtAPIAdapter
