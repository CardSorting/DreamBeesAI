import { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronLeft, ChevronRight } from 'lucide-react'

interface ModelInfo {
  architecture: string
  size_gb?: number
  is_fallback?: boolean
  recommended_steps?: { default: number }
  recommended_cfg?: { default: number }
}

interface ModelCarouselProps {
  models: Record<string, ModelInfo>
  loading?: boolean
}

const ModelCarousel = ({ models, loading = false }: ModelCarouselProps) => {
  const [currentSlide, setCurrentSlide] = useState(0)
  const [isAutoPlaying, setIsAutoPlaying] = useState(true)
  const autoPlayRef = useRef<number | null>(null)
  
  const modelsArray = Object.entries(models)
  const modelsPerSlide = 4
  const totalSlides = Math.ceil(modelsArray.length / modelsPerSlide)
  
  // Auto-play functionality
  useEffect(() => {
    if (isAutoPlaying && totalSlides > 1) {
      autoPlayRef.current = setInterval(() => {
        setCurrentSlide((prev) => (prev + 1) % totalSlides)
      }, 5000) // Change slide every 5 seconds
    }
    
    return () => {
      if (autoPlayRef.current) {
        clearInterval(autoPlayRef.current)
      }
    }
  }, [isAutoPlaying, totalSlides])
  
  const goToSlide = (slideIndex: number) => {
    setCurrentSlide(slideIndex)
    setIsAutoPlaying(false) // Stop auto-play when user manually navigates
  }
  
  const goToPrevious = () => {
    setCurrentSlide((prev) => (prev - 1 + totalSlides) % totalSlides)
    setIsAutoPlaying(false)
  }
  
  const goToNext = () => {
    setCurrentSlide((prev) => (prev + 1) % totalSlides)
    setIsAutoPlaying(false)
  }
  
  const getCurrentSlideModels = () => {
    const startIndex = currentSlide * modelsPerSlide
    const endIndex = Math.min(startIndex + modelsPerSlide, modelsArray.length)
    return modelsArray.slice(startIndex, endIndex)
  }
  
  if (loading) {
    return (
      <div className="flex items-center justify-center py-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-3 text-gray-600">Loading available models...</span>
      </div>
    )
  }
  
  if (!models || modelsArray.length === 0) {
    return (
      <div className="text-center py-8 text-gray-600">
        <p>No models available. Please check your connection.</p>
      </div>
    )
  }
  
  // If we have 4 or fewer models, show them in a simple grid without carousel
  if (modelsArray.length <= modelsPerSlide) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {modelsArray.map(([modelName, modelInfo]) => (
          <ModelCard key={modelName} modelName={modelName} modelInfo={modelInfo} />
        ))}
      </div>
    )
  }
  
  return (
    <div className="relative">
      {/* Carousel Container */}
      <div className="overflow-hidden rounded-lg">
        <AnimatePresence mode="wait">
          <motion.div
            key={currentSlide}
            initial={{ opacity: 0, x: 300 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -300 }}
            transition={{ duration: 0.3, ease: "easeInOut" }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4"
          >
            {getCurrentSlideModels().map(([modelName, modelInfo]) => (
              <ModelCard key={modelName} modelName={modelName} modelInfo={modelInfo} />
            ))}
          </motion.div>
        </AnimatePresence>
      </div>
      
      {/* Navigation Controls */}
      {totalSlides > 1 && (
        <>
          {/* Previous Button */}
          <button
            onClick={goToPrevious}
            className="absolute left-0 top-1/2 -translate-y-1/2 -translate-x-4 bg-white shadow-lg rounded-full p-2 hover:bg-gray-50 transition-colors z-10"
            aria-label="Previous models"
          >
            <ChevronLeft className="h-5 w-5 text-gray-600" />
          </button>
          
          {/* Next Button */}
          <button
            onClick={goToNext}
            className="absolute right-0 top-1/2 -translate-y-1/2 translate-x-4 bg-white shadow-lg rounded-full p-2 hover:bg-gray-50 transition-colors z-10"
            aria-label="Next models"
          >
            <ChevronRight className="h-5 w-5 text-gray-600" />
          </button>
          
          {/* Slide Indicators */}
          <div className="flex justify-center space-x-2 mt-6">
            {Array.from({ length: totalSlides }, (_, index) => (
              <button
                key={index}
                onClick={() => goToSlide(index)}
                className={`w-3 h-3 rounded-full transition-colors ${
                  index === currentSlide
                    ? 'bg-blue-600'
                    : 'bg-gray-300 hover:bg-gray-400'
                }`}
                aria-label={`Go to slide ${index + 1}`}
              />
            ))}
          </div>
          
          {/* Auto-play Toggle */}
          <div className="flex justify-center mt-4">
            <button
              onClick={() => setIsAutoPlaying(!isAutoPlaying)}
              className={`px-4 py-2 text-sm rounded-lg transition-colors ${
                isAutoPlaying
                  ? 'bg-blue-100 text-blue-700 hover:bg-blue-200'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {isAutoPlaying ? 'Pause Auto-play' : 'Resume Auto-play'}
            </button>
          </div>
          
          {/* Slide Counter */}
          <div className="text-center mt-2 text-sm text-gray-500">
            {currentSlide + 1} of {totalSlides} • {modelsArray.length} models total
          </div>
        </>
      )}
    </div>
  )
}

// Model Card Component
const ModelCard = ({ modelName, modelInfo }: { modelName: string; modelInfo: ModelInfo }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.2 }}
    className="border border-gray-200 rounded-lg p-4 bg-white hover:shadow-md transition-shadow"
  >
    <h3 className="font-semibold text-gray-900 mb-2 text-sm">{modelName}</h3>
    <div className="space-y-2 text-xs text-gray-600">
      <p><span className="font-medium">Architecture:</span> {modelInfo.architecture}</p>
      {modelInfo.size_gb && (
        <p><span className="font-medium">Size:</span> {modelInfo.size_gb.toFixed(2)} GB</p>
      )}
      {modelInfo.is_fallback && (
        <p className="text-blue-600 font-medium">⭐ Default Model</p>
      )}
      {modelInfo.recommended_steps && (
        <p><span className="font-medium">Steps:</span> {modelInfo.recommended_steps.default || 'N/A'}</p>
      )}
      {modelInfo.recommended_cfg && (
        <p><span className="font-medium">CFG:</span> {modelInfo.recommended_cfg.default || 'N/A'}</p>
      )}
    </div>
  </motion.div>
)

export default ModelCarousel
