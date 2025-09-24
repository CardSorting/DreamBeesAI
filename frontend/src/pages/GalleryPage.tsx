import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Image as ImageIcon, 
  Download, 
  Trash2, 
  RefreshCw, 
  Eye,
  Calendar,
  FileImage,
  AlertCircle,
  History,
} from 'lucide-react'
import toast from 'react-hot-toast'
import { DreamFastAPI } from '../services/api'
import { sessionManager } from '../services/session'

interface SavedImage {
  filename: string
  url: string
  created_at?: string
}

interface GenerationHistoryItem {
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

export default function GalleryPage() {
  const [images, setImages] = useState<SavedImage[]>([])
  const [history, setHistory] = useState<GenerationHistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedImage, setSelectedImage] = useState<SavedImage | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'gallery' | 'history'>('gallery')

  // Load session history
  const loadHistory = async () => {
    try {
      const sessionId = sessionManager.getSessionId()
      if (!sessionId) return

      const result = await DreamFastAPI.getSessionHistory(sessionId, 100)
      if (result.success && result.history) {
        setHistory(result.history)
        console.log(`✅ Loaded ${result.history.length} history records`)
      }
    } catch (error) {
      console.error('❌ Failed to load session history:', error)
    }
  }

  // Load saved images
  const loadImages = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const result = await DreamFastAPI.getSavedImages()
      
      if (result.success && result.images) {
        // Convert filenames to full URLs
        const imageList = result.images.map(filename => ({
          filename,
          url: `/public/generated/${filename}`,
          created_at: extractDateFromFilename(filename)
        }))
        setImages(imageList)
        
        // Only show success toast if we loaded images
        if (imageList.length > 0) {
          toast.success(`Loaded ${imageList.length} images from gallery`)
        }
      } else {
        // If API returns success but no images, that's okay
        if (result.success && (!result.images || result.images.length === 0)) {
          setImages([])
        } else {
          setError(result.error || 'Failed to load images')
          toast.error(result.error || 'Failed to load images')
        }
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to load images'
      
      // Check if it's a network error
      if (error instanceof Error && error.message.includes('Network')) {
        setError('Unable to connect to the server. Please check your connection and try again.')
      } else if (error instanceof Error && error.message.includes('404')) {
        setError('Gallery service is not available. The server may be starting up.')
      } else {
        setError(errorMessage)
      }
      
      toast.error('Failed to load gallery images')
      console.error('Gallery loading error:', error)
    } finally {
      setLoading(false)
    }
  }

  // Extract date from filename (dreamfast-2024-01-15T14-30-25-123Z.png)
  const extractDateFromFilename = (filename: string): string => {
    const match = filename.match(/dreamfast-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-\d{3}Z)\.png/)
    if (match) {
      // Convert back to ISO format and create date
      const isoString = match[1].replace(/-/g, ':').replace(/:/g, '-')
      const date = new Date(isoString.replace(/(\d{4}-\d{2}-\d{2}T\d{2})-(\d{2})-(\d{2})-(\d{3}Z)/, '$1:$2:$3.$4'))
      return date.toLocaleString()
    }
    return 'Unknown date'
  }

  // Download image
  const handleDownload = async (image: SavedImage) => {
    try {
      const response = await fetch(image.url)
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = image.filename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
      toast.success('Image downloaded successfully!')
    } catch (error) {
      toast.error('Failed to download image')
    }
  }

  // Delete image (placeholder - would need backend implementation)
  const handleDelete = (_image: SavedImage) => {
    toast.error('Delete functionality not yet implemented')
  }

  // Load images and history on component mount
  useEffect(() => {
    const loadData = async () => {
      await Promise.all([
        loadImages(),
        loadHistory()
      ])
    }
    loadData()
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Image Gallery</h1>
            <p className="text-gray-600">View and manage your generated images and history</p>
          </div>
          <button
            onClick={() => {
              if (activeTab === 'gallery') {
                loadImages()
              } else {
                loadHistory()
              }
            }}
            disabled={loading}
            className="btn-outline flex items-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        {/* Tabs */}
        <div className="flex space-x-1 mb-8 bg-gray-100 p-1 rounded-lg w-fit">
          <button
            onClick={() => setActiveTab('gallery')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2 ${
              activeTab === 'gallery'
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <FileImage className="h-4 w-4" />
            Gallery ({images.length})
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center gap-2 ${
              activeTab === 'history'
                ? 'bg-white text-gray-900 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            <History className="h-4 w-4" />
            History ({history.length})
          </button>
        </div>

        {/* Gallery Tab Content */}
        {activeTab === 'gallery' && (
          <>
            {/* Loading State with Skeleton */}
            {loading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
            {Array.from({ length: 8 }).map((_, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: index * 0.1 }}
                className="card animate-pulse"
              >
                <div className="card-body p-0">
                  <div className="aspect-square bg-gray-200 rounded-t-lg"></div>
                  <div className="p-4">
                    <div className="h-3 bg-gray-200 rounded mb-2"></div>
                    <div className="flex gap-2">
                      <div className="h-6 bg-gray-200 rounded flex-1"></div>
                      <div className="h-6 bg-gray-200 rounded flex-1"></div>
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <div className="card border-red-200 bg-red-50">
            <div className="card-body">
              <div className="flex items-center text-red-800 mb-4">
                <AlertCircle className="h-5 w-5 mr-2" />
                <span className="font-medium">Unable to load gallery</span>
              </div>
              <p className="text-red-700 mb-4">{error}</p>
              
              <div className="space-y-3">
                <button
                  onClick={loadImages}
                  className="btn-outline w-full sm:w-auto"
                >
                  <RefreshCw className="h-4 w-4 mr-2" />
                  Try Again
                </button>
                
                <div className="text-sm text-red-600">
                  <p className="font-medium mb-1">Troubleshooting tips:</p>
                  <ul className="list-disc list-inside space-y-1">
                    <li>Make sure the backend server is running</li>
                    <li>Check your internet connection</li>
                    <li>Try refreshing the page</li>
                    <li>Generate some images first if the gallery is empty</li>
                  </ul>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Empty State */}
        {!loading && !error && images.length === 0 && (
          <div className="card">
            <div className="card-body text-center py-12">
              <FileImage className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No images yet</h3>
              <p className="text-gray-600 mb-6">
                Generate some images and save them to the gallery to see them here.
              </p>
              <a
                href="/generate"
                className="btn-primary"
              >
                <ImageIcon className="h-4 w-4 mr-2" />
                Generate Images
              </a>
            </div>
          </div>
        )}

        {/* Image Grid */}
        {!loading && !error && images.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
            {images.map((image, index) => (
              <motion.div
                key={image.filename}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="card group cursor-pointer"
                onClick={() => setSelectedImage(image)}
              >
                <div className="card-body p-0">
                  <div className="aspect-square bg-gray-100 rounded-t-lg overflow-hidden">
                    <img
                      src={image.url}
                      alt={image.filename}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-200"
                      loading="lazy"
                      onError={(e) => {
                        const target = e.target as HTMLImageElement
                        target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjU2IiBoZWlnaHQ9IjI1NiIgdmlld0JveD0iMCAwIDI1NiAyNTYiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIyNTYiIGhlaWdodD0iMjU2IiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik0xMjggNjRMMTYwIDEyOEwxMjggMTkyTDk2IDEyOEwxMjggNjRaIiBmaWxsPSIjOUI5QkI5Ii8+Cjx0ZXh0IHg9IjEyOCIgeT0iMTM2IiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjNkI3MjgwIiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSIxMiI+SW1hZ2UgRXJyb3I8L3RleHQ+Cjwvc3ZnPgo='
                        target.alt = 'Image failed to load'
                      }}
                    />
                  </div>
                  <div className="p-4">
                    <div className="flex items-center text-xs text-gray-500 mb-2">
                      <Calendar className="h-3 w-3 mr-1" />
                      {image.created_at}
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          setSelectedImage(image)
                        }}
                        className="btn-outline flex-1 text-xs py-1 px-2"
                        title="View full size"
                      >
                        <Eye className="h-3 w-3 mr-1" />
                        View
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          handleDownload(image)
                        }}
                        className="btn-outline flex-1 text-xs py-1 px-2"
                        title="Download image"
                      >
                        <Download className="h-3 w-3 mr-1" />
                        Save
                      </button>
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}

            {/* Image Count */}
            {!loading && !error && images.length > 0 && (
              <div className="mt-8 text-center">
                <p className="text-sm text-gray-500">
                  {images.length} {images.length === 1 ? 'image' : 'images'} in gallery
                </p>
              </div>
            )}
          </>
        )}

        {/* History Tab Content */}
        {activeTab === 'history' && (
          <>
            {/* Loading State */}
            {loading && (
              <div className="space-y-4">
                {Array.from({ length: 5 }).map((_, index) => (
                  <div key={index} className="card animate-pulse">
                    <div className="card-body">
                      <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                      <div className="h-3 bg-gray-200 rounded w-1/2 mb-4"></div>
                      <div className="h-3 bg-gray-200 rounded w-1/4"></div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Error State */}
            {error && !loading && (
              <div className="card border-red-200 bg-red-50">
                <div className="card-body">
                  <div className="flex items-center text-red-800 mb-4">
                    <AlertCircle className="h-5 w-5 mr-2" />
                    <span className="font-medium">Unable to load history</span>
                  </div>
                  <p className="text-red-700 mb-4">{error}</p>
                  <button
                    onClick={loadHistory}
                    className="btn-outline"
                  >
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Try Again
                  </button>
                </div>
              </div>
            )}

            {/* Empty History State */}
            {!loading && !error && history.length === 0 && (
              <div className="card">
                <div className="card-body text-center py-12">
                  <History className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No generation history</h3>
                  <p className="text-gray-600 mb-6">
                    Your image generation history will appear here once you start creating images.
                  </p>
                  <a
                    href="/generate"
                    className="btn-primary"
                  >
                    <ImageIcon className="h-4 w-4 mr-2" />
                    Generate Images
                  </a>
                </div>
              </div>
            )}

            {/* History List */}
            {!loading && !error && history.length > 0 && (
              <div className="space-y-4">
                {history.map((item, index) => (
                  <motion.div
                    key={item.id || index}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className="card"
                  >
                    <div className="card-body">
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex-1">
                          <h3 className="font-medium text-gray-900 mb-1 line-clamp-2">
                            {item.prompt}
                          </h3>
                          {item.negative_prompt && (
                            <p className="text-sm text-gray-600 mb-2 line-clamp-1">
                              Negative: {item.negative_prompt}
                            </p>
                          )}
                        </div>
                        {item.image_path && (
                          <img
                            src={item.image_path}
                            alt="Generated image"
                            className="w-16 h-16 object-cover rounded-lg ml-4"
                            onError={(e) => {
                              const target = e.target as HTMLImageElement
                              target.style.display = 'none'
                            }}
                          />
                        )}
                      </div>
                      
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm text-gray-600 mb-3">
                        <div>
                          <span className="font-medium">Size:</span> {item.width}×{item.height}
                        </div>
                        <div>
                          <span className="font-medium">Steps:</span> {item.num_inference_steps}
                        </div>
                        <div>
                          <span className="font-medium">CFG:</span> {item.guidance_scale}
                        </div>
                        <div>
                          <span className="font-medium">Seed:</span> {item.seed || 'Random'}
                        </div>
                      </div>
                      
                      <div className="flex items-center justify-between text-sm text-gray-500">
                        <div className="flex items-center gap-4">
                          <span>Model: {item.model_name || 'Default'}</span>
                          <span>Scheduler: {item.scheduler}</span>
                          {item.lora_scale && (
                            <span>LoRA: {item.lora_scale}</span>
                          )}
                        </div>
                        <div className="flex items-center gap-1">
                          <Calendar className="h-3 w-3" />
                          {new Date(item.created_at).toLocaleDateString()}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            )}

            {/* History Count */}
            {!loading && !error && history.length > 0 && (
              <div className="mt-8 text-center">
                <p className="text-sm text-gray-500">
                  {history.length} {history.length === 1 ? 'generation' : 'generations'} in history
                </p>
              </div>
            )}
          </>
        )}
      </div>

      {/* Image Modal */}
      {selectedImage && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-75">
          <div className="relative max-w-4xl max-h-[90vh] mx-4">
            <button
              onClick={() => setSelectedImage(null)}
              className="absolute -top-10 right-0 text-white hover:text-gray-300"
            >
              <svg className="h-8 w-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
            <div className="bg-white rounded-lg overflow-hidden">
              <img
                src={selectedImage.url}
                alt={selectedImage.filename}
                className="max-w-full max-h-[80vh] object-contain"
                onError={(e) => {
                  const target = e.target as HTMLImageElement
                  target.src = 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNTEyIiBoZWlnaHQ9IjUxMiIgdmlld0JveD0iMCAwIDUxMiA1MTIiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSI1MTIiIGhlaWdodD0iNTEyIiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik0yNTYgMTI4TDMxMiAyNTZMMjU2IDM4NEwyMDAgMjU2TDI1NiAxMjhaIiBmaWxsPSIjOUI5QkI5Ii8+Cjx0ZXh0IHg9IjI1NiIgeT0iMjcyIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmaWxsPSIjNkI3MjgwIiBmb250LWZhbWlseT0ic2Fucy1zZXJpZiIgZm9udC1zaXplPSIyNCI+SW1hZ2UgRXJyb3I8L3RleHQ+Cjwvc3ZnPgo='
                  target.alt = 'Image failed to load'
                }}
              />
              <div className="p-4 border-t border-gray-200">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-900">{selectedImage.filename}</h3>
                    <p className="text-sm text-gray-500">{selectedImage.created_at}</p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => handleDownload(selectedImage)}
                      className="btn-primary"
                    >
                      <Download className="h-4 w-4 mr-2" />
                      Download
                    </button>
                    <button
                      onClick={() => handleDelete(selectedImage)}
                      className="btn-outline text-red-600 border-red-300 hover:bg-red-50"
                    >
                      <Trash2 className="h-4 w-4 mr-2" />
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
