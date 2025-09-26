import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  ArrowLeft,
  Download, 
  Trash2, 
  RefreshCw, 
  Calendar,
  FileImage,
  AlertCircle,
  Settings,
  Hash,
  Ruler,
  Clock,
  Cpu,
  MemoryStick,
  Zap,
  Target,
  Palette,
  Layers,
} from 'lucide-react'
import toast from 'react-hot-toast'
import DreamBeesArtAPIAdapter from '../services/api-adapter'
import { sessionManager } from '../services/session'
import ConfirmDialog from '../components/ConfirmDialog'

interface GenerationRecord {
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
}

export default function ImageDetailPage() {
  const { filename } = useParams<{ filename: string }>()
  const navigate = useNavigate()
  const [generationRecord, setGenerationRecord] = useState<GenerationRecord | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)

  // Load generation record for the image
  const loadGenerationRecord = async () => {
    if (!filename) {
      setError('No image filename provided')
      setLoading(false)
      return
    }

    setLoading(true)
    setError(null)
    
    try {
      // First, try to get metadata directly by filename
      const metadataResult = await DreamBeesArtAPIAdapter.getImageMetadata(filename)
      
      if (metadataResult.success && metadataResult.record) {
        setGenerationRecord(metadataResult.record)
        console.log(`✅ Found generation record for ${filename} via metadata endpoint`)
        setLoading(false)
        return
      }

      // Fallback: Get session history and find the record for this image
      const sessionId = sessionManager.getSessionId()
      if (!sessionId) {
        setError('No active session found')
        setLoading(false)
        return
      }

      const result = await DreamBeesArtAPIAdapter.getSessionHistory(sessionId, 1000) // Get more records to find the image
      
      if (result.success && result.history) {
        // Find the record that matches this image filename
        let record = result.history.find(item => {
          if (item.image_path) {
            const pathFilename = item.image_path.split('/').pop()
            return pathFilename === filename
          }
          return false
        })

        // If no exact match found, try to find a record with a similar filename pattern
        if (!record) {
          record = result.history.find(item => {
            if (item.image_path) {
              const pathFilename = item.image_path.split('/').pop()
              // Check if filenames are similar (same timestamp or similar pattern)
              const filenameBase = filename.replace(/\.png$/, '')
              const pathFilenameBase = pathFilename?.replace(/\.png$/, '') || ''
              
              // Try to match by timestamp or similar pattern
              return pathFilenameBase.includes(filenameBase.slice(-8)) || 
                     filenameBase.includes(pathFilenameBase.slice(-8)) ||
                     pathFilename === filename
            }
            return false
          })
        }

        // If still no match, try to find the most recent record without an image_path
        if (!record) {
          record = result.history.find(item => !item.image_path || item.image_path === '')
        }

        if (record) {
          setGenerationRecord(record)
          console.log(`✅ Found generation record for ${filename} via session history`)
        } else {
          setError('Generation record not found for this image')
        }
      } else {
        setError(result.error || 'Failed to load generation history')
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to load image details'
      setError(errorMessage)
      console.error('Failed to load generation record:', error)
    } finally {
      setLoading(false)
    }
  }

  // Download image
  const handleDownload = async () => {
    if (!filename) return
    
    try {
      const imageUrl = `/public/generated/${filename}`
      const response = await fetch(imageUrl)
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = filename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      toast.success('Image downloaded successfully!')
    } catch (error) {
      toast.error('Failed to download image')
    }
  }

  // Show delete confirmation dialog
  const handleDelete = () => {
    setShowDeleteConfirm(true)
  }

  // Confirm delete action
  const handleConfirmDelete = async () => {
    if (!filename) return
    
    try {
      const result = await DreamBeesArtAPIAdapter.deleteImage(filename)
      
      if (result.success) {
        toast.success('Image deleted successfully!')
        // Navigate back to gallery after successful deletion
        navigate('/gallery')
      } else {
        toast.error(result.error || 'Failed to delete image')
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to delete image'
      toast.error(errorMessage)
      console.error('Delete error:', error)
    }
  }

  // Load data on component mount
  useEffect(() => {
    loadGenerationRecord()
  }, [filename])

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
              <p className="text-gray-600">Loading image details...</p>
            </div>
          </div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="card border-red-200 bg-red-50 max-w-md">
              <div className="card-body text-center">
                <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-red-800 mb-2">Error Loading Image</h3>
                <p className="text-red-700 mb-4">{error}</p>
                <div className="space-y-2">
                  <button
                    onClick={loadGenerationRecord}
                    className="btn-outline w-full"
                  >
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Try Again
                  </button>
                  <button
                    onClick={() => navigate('/gallery')}
                    className="btn-outline w-full"
                  >
                    <ArrowLeft className="h-4 w-4 mr-2" />
                    Back to Gallery
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  if (!generationRecord) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-6xl mx-auto px-4">
          <div className="flex items-center justify-center min-h-[400px]">
            <div className="card max-w-md">
              <div className="card-body text-center">
                <FileImage className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">Image Not Found</h3>
                <p className="text-gray-600 mb-4">No generation record found for this image.</p>
                <button
                  onClick={() => navigate('/gallery')}
                  className="btn-outline w-full"
                >
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Back to Gallery
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  const imageUrl = `/public/generated/${filename}`

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-6xl mx-auto px-4">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-4">
            <button
              onClick={() => navigate('/gallery')}
              className="btn-outline flex items-center gap-2"
            >
              <ArrowLeft className="h-4 w-4" />
              Back to Gallery
            </button>
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2">Image Details</h1>
              <p className="text-gray-600">{filename}</p>
            </div>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleDownload}
              className="btn-primary flex items-center gap-2"
            >
              <Download className="h-4 w-4" />
              Download
            </button>
            <button
              onClick={handleDelete}
              className="btn-outline text-red-600 border-red-300 hover:bg-red-50 flex items-center gap-2"
            >
              <Trash2 className="h-4 w-4" />
              Delete
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Image Display */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
            className="space-y-4"
          >
            <div className="card">
              <div className="card-body p-0">
                <div className="aspect-square bg-gray-100 rounded-t-lg overflow-hidden">
                  <img
                    src={imageUrl}
                    alt={filename}
                    className="w-full h-full object-contain"
                    onError={(e) => {
                      const target = e.target as HTMLImageElement
                      target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNTEyIiBoZWlnaHQ9IjUxMiIgdmlld0JveD0iMCAwIDUxMiA1MTIiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSI1MTIiIGhlaWdodD0iNTEyIiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik0yNTYgMTI4TDMxMiAyNTZMMjU2IDM4NEwyMDAgMjU2TDI1NiAxMjhaIiBmaWxsPSIjOUI5QkI5Ii8+Cjx0ZXh0IHg9IjI1NiIgeT0iMjcyIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjNkI3MjgwIiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSIyNCI+SW1hZ2UgRXJyb3I8L3RleHQ+Cjwvc3ZnPgo='
                      target.alt = 'Image failed to load'
                    }}
                  />
                </div>
                <div className="p-4 border-t border-gray-200">
                  <div className="flex items-center text-sm text-gray-500">
                    <Calendar className="h-4 w-4 mr-2" />
                    {new Date(generationRecord.created_at).toLocaleString()}
                  </div>
                </div>
              </div>
            </div>
          </motion.div>

          {/* Metadata Display */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="space-y-6"
          >
            {/* Prompt Section */}
            <div className="card">
              <div className="card-body">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Palette className="h-5 w-5" />
                  Prompt
                </h3>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Positive Prompt</label>
                    <div className="p-3 bg-gray-50 rounded-lg border">
                      <p className="text-gray-900 whitespace-pre-wrap">{generationRecord.prompt}</p>
                    </div>
                  </div>
                  {generationRecord.negative_prompt && (
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">Negative Prompt</label>
                      <div className="p-3 bg-red-50 rounded-lg border border-red-200">
                        <p className="text-red-900 whitespace-pre-wrap">{generationRecord.negative_prompt}</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Generation Parameters */}
            <div className="card">
              <div className="card-body">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Settings className="h-5 w-5" />
                  Generation Parameters
                </h3>
                <div className="grid grid-cols-2 gap-4">
                  <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                    <Ruler className="h-5 w-5 text-blue-600" />
                    <div>
                      <p className="text-sm font-medium text-gray-700">Dimensions</p>
                      <p className="text-lg font-semibold text-gray-900">{generationRecord.width} × {generationRecord.height}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                    <Clock className="h-5 w-5 text-green-600" />
                    <div>
                      <p className="text-sm font-medium text-gray-700">Steps</p>
                      <p className="text-lg font-semibold text-gray-900">{generationRecord.num_inference_steps}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                    <Target className="h-5 w-5 text-purple-600" />
                    <div>
                      <p className="text-sm font-medium text-gray-700">CFG Scale</p>
                      <p className="text-lg font-semibold text-gray-900">{generationRecord.guidance_scale}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                    <Hash className="h-5 w-5 text-orange-600" />
                    <div>
                      <p className="text-sm font-medium text-gray-700">Seed</p>
                      <p className="text-lg font-semibold text-gray-900">{generationRecord.seed || 'Random'}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Model Information */}
            <div className="card">
              <div className="card-body">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Layers className="h-5 w-5" />
                  Model Information
                </h3>
                <div className="space-y-3">
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="text-sm font-medium text-gray-700">Model</span>
                    <span className="text-sm font-semibold text-gray-900">{generationRecord.model_name || 'Default'}</span>
                  </div>
                  <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                    <span className="text-sm font-medium text-gray-700">Scheduler</span>
                    <span className="text-sm font-semibold text-gray-900">{generationRecord.scheduler}</span>
                  </div>
                  {generationRecord.lora_scale && (
                    <div className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                      <span className="text-sm font-medium text-gray-700">LoRA Scale</span>
                      <span className="text-sm font-semibold text-gray-900">{generationRecord.lora_scale}</span>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Performance Metadata */}
            {generationRecord.metadata && (
              <div className="card">
                <div className="card-body">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <Zap className="h-5 w-5" />
                    Performance Metrics
                  </h3>
                  <div className="grid grid-cols-2 gap-4">
                    {generationRecord.metadata.inference_time && (
                      <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                        <Clock className="h-5 w-5 text-blue-600" />
                        <div>
                          <p className="text-sm font-medium text-gray-700">Inference Time</p>
                          <p className="text-lg font-semibold text-gray-900">{generationRecord.metadata.inference_time.toFixed(2)}s</p>
                        </div>
                      </div>
                    )}
                    {generationRecord.metadata.total_time && (
                      <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                        <Clock className="h-5 w-5 text-green-600" />
                        <div>
                          <p className="text-sm font-medium text-gray-700">Total Time</p>
                          <p className="text-lg font-semibold text-gray-900">{generationRecord.metadata.total_time.toFixed(2)}s</p>
                        </div>
                      </div>
                    )}
                    {generationRecord.metadata.memory_usage_mb && (
                      <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                        <MemoryStick className="h-5 w-5 text-purple-600" />
                        <div>
                          <p className="text-sm font-medium text-gray-700">Memory Usage</p>
                          <p className="text-lg font-semibold text-gray-900">{generationRecord.metadata.memory_usage_mb.toFixed(1)} MB</p>
                        </div>
                      </div>
                    )}
                    {generationRecord.metadata.peak_memory_mb && (
                      <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                        <Cpu className="h-5 w-5 text-orange-600" />
                        <div>
                          <p className="text-sm font-medium text-gray-700">Peak Memory</p>
                          <p className="text-lg font-semibold text-gray-900">{generationRecord.metadata.peak_memory_mb.toFixed(1)} MB</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}
          </motion.div>
        </div>
      </div>

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={showDeleteConfirm}
        onClose={() => setShowDeleteConfirm(false)}
        onConfirm={handleConfirmDelete}
        title="Delete Image"
        message={`Are you sure you want to delete "${filename}"?\n\nThis action cannot be undone and will permanently remove the image from your gallery.`}
        confirmText="Delete"
        cancelText="Cancel"
        type="danger"
      />
    </div>
  )
}
