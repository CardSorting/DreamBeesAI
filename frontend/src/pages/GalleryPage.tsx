import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { 
  Image as ImageIcon, 
  Download, 
  RefreshCw, 
  Eye,
  Calendar,
  FileImage,
  AlertCircle,
} from 'lucide-react'
import toast from 'react-hot-toast'
import DreamBeesArtAPIAdapter from '../services/api-adapter'

interface SavedImage {
  filename: string
  url: string
  created_at?: string
}


export default function GalleryPage() {
  const navigate = useNavigate()
  const [images, setImages] = useState<SavedImage[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [initialLoad, setInitialLoad] = useState(true)
  const hasLoadedRef = useRef(false)


  // Load saved images
  const loadImages = async (showSuccessToast: boolean = false) => {
    // Prevent multiple simultaneous calls
    if (loading) return
    
    setLoading(true)
    setError(null)
    
    try {
      console.log('🔄 Loading gallery images...')
      const result = await DreamBeesArtAPIAdapter.getSavedImages()
      console.log('📸 Gallery API result:', result)
      
      if (result.success && result.images) {
        // Convert GalleryImage objects to SavedImage format
        const imageList = result.images.map(image => ({
          filename: typeof image === 'string' ? image : image.filename,
          url: typeof image === 'string' ? `/public/generated/${image}` : `/public/generated/${image.filename}`,
          created_at: typeof image === 'string' ? extractDateFromFilename(image) : formatDate(image.created_at)
        }))
        setImages(imageList)
        console.log('✅ Loaded images:', imageList)
        
        // Only show success toast if explicitly requested and we loaded images
        if (showSuccessToast && imageList.length > 0) {
          toast.success(`Loaded ${imageList.length} images from gallery`)
        }
      } else {
        // If API returns success but no images, that's okay
        if (result.success && (!result.images || result.images.length === 0)) {
          setImages([])
          console.log('📭 No images in gallery')
        } else {
          const errorMsg = result.error || 'Failed to load images'
          setError(errorMsg)
          toast.error(errorMsg)
          console.error('❌ Gallery API error:', errorMsg)
        }
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to load images'
      
      // Check if it's a network error
      if (error instanceof Error && error.message.includes('Network')) {
        const networkError = 'Unable to connect to the server. Please check your connection and try again.'
        setError(networkError)
        toast.error(networkError)
      } else if (error instanceof Error && error.message.includes('404')) {
        const serviceError = 'Gallery service is not available. The server may be starting up.'
        setError(serviceError)
        toast.error(serviceError)
      } else {
        setError(errorMessage)
        toast.error(errorMessage)
      }
      
      console.error('❌ Gallery loading error:', error)
    } finally {
      setLoading(false)
      setInitialLoad(false)
      console.log('🏁 Gallery loading finished')
    }
  }

  // Extract date from filename (dreambeesart-2024-01-15T14-30-25-123Z.png)
  const extractDateFromFilename = (filename: string): string => {
    const match = filename.match(/dreambeesart-(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-\d{3}Z)\.png/)
    if (match) {
      // Convert back to ISO format and create date
      const isoString = match[1].replace(/-/g, ':').replace(/:/g, '-')
      const date = new Date(isoString.replace(/(\d{4}-\d{2}-\d{2}T\d{2})-(\d{2})-(\d{2})-(\d{3}Z)/, '$1:$2:$3.$4'))
      return date.toLocaleString()
    }
    return 'Unknown date'
  }

  // Format ISO date string to readable format
  const formatDate = (isoString: string): string => {
    try {
      const date = new Date(isoString)
      return date.toLocaleString()
    } catch (error) {
      console.error('Error formatting date:', error)
      return 'Unknown date'
    }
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


  // Load images on component mount
  useEffect(() => {
    // Prevent duplicate calls in React.StrictMode
    if (!hasLoadedRef.current) {
      hasLoadedRef.current = true
      loadImages(false) // Don't show success toast on initial load
    }
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Image Gallery</h1>
            <p className="text-gray-600">View and manage your generated images</p>
          </div>
          <button
            onClick={() => loadImages(true)}
            disabled={loading}
            className="btn-outline flex items-center gap-2"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>


            {/* Loading State with Skeleton */}
            {(loading || initialLoad) && (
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
        {error && !loading && !initialLoad && (
          <div className="card border-red-200 bg-red-50">
            <div className="card-body">
              <div className="flex items-center text-red-800 mb-4">
                <AlertCircle className="h-5 w-5 mr-2" />
                <span className="font-medium">Unable to load gallery</span>
              </div>
              <p className="text-red-700 mb-4">{error}</p>
              
              <div className="space-y-3">
                <button
                  onClick={() => loadImages(false)}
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
        {!loading && !initialLoad && !error && images.length === 0 && (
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
        {!loading && !initialLoad && !error && images.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-6">
            {images.map((image, index) => (
              <motion.div
                key={image.filename}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="card group cursor-pointer"
                onClick={() => navigate(`/gallery/${image.filename}`)}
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
                          navigate(`/gallery/${image.filename}`)
                        }}
                        className="btn-outline flex-1 text-xs py-1 px-2"
                        title="View details"
                      >
                        <Eye className="h-3 w-3 mr-1" />
                        Details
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
        {!loading && !initialLoad && !error && images.length > 0 && (
          <div className="mt-8 text-center">
            <p className="text-sm text-gray-500">
              {images.length} {images.length === 1 ? 'image' : 'images'} in gallery
            </p>
          </div>
        )}

      </div>

    </div>
  )
}
