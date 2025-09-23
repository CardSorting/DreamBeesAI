import { useState } from 'react'
import { motion } from 'framer-motion'
import { Download, ZoomIn, Clock, Cpu, Zap, Sparkles } from 'lucide-react'
import { DreamFastAPI } from '../services/api'
import { GenerationMetadata } from '../types/api'

interface ImagePreviewProps {
  imageData?: string
  metadata?: GenerationMetadata
  onDownload: () => void
}

export default function ImagePreview({ imageData, metadata, onDownload }: ImagePreviewProps) {
  const [isZoomed, setIsZoomed] = useState(false)

  if (!imageData) {
    return (
      <div className="aspect-square bg-gray-100 rounded-lg flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 bg-gray-200 rounded-full flex items-center justify-center mx-auto mb-4">
            <ZoomIn className="h-8 w-8 text-gray-400" />
          </div>
          <p className="text-gray-500">No image to preview</p>
        </div>
      </div>
    )
  }

  const imageUrl = DreamFastAPI.createImageUrl(imageData)

  return (
    <div className="space-y-4">
      {/* Image */}
      <div className="relative group">
        <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden">
          <img
            src={imageUrl}
            alt="Generated image"
            className="w-full h-full object-cover cursor-pointer transition-transform duration-300 group-hover:scale-105"
            onClick={() => setIsZoomed(true)}
          />
        </div>
        
        {/* Download button overlay */}
        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <button
            onClick={onDownload}
            className="btn-primary btn-sm shadow-lg"
          >
            <Download className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Metadata */}
      {metadata && (
        <div className="space-y-3">
          {/* Performance Stats */}
          <div className="grid grid-cols-2 gap-3">
            <div className="flex items-center space-x-2 text-sm">
              <Clock className="h-4 w-4 text-gray-400" />
              <span className="text-gray-600">Total:</span>
              <span className="font-medium">{metadata.total_time.toFixed(1)}s</span>
            </div>
            <div className="flex items-center space-x-2 text-sm">
              <Cpu className="h-4 w-4 text-gray-400" />
              <span className="text-gray-600">Inference:</span>
              <span className="font-medium">{metadata.inference_time.toFixed(1)}s</span>
            </div>
          </div>

          {metadata.waifu2x_time > 0 && (
            <div className="flex items-center space-x-2 text-sm">
              <Sparkles className="h-4 w-4 text-purple-400" />
              <span className="text-gray-600">Enhancement:</span>
              <span className="font-medium">{metadata.waifu2x_time.toFixed(1)}s</span>
            </div>
          )}

          {/* Memory Usage */}
          <div className="flex items-center space-x-2 text-sm">
            <Zap className="h-4 w-4 text-gray-400" />
            <span className="text-gray-600">Memory:</span>
            <span className="font-medium">{metadata.peak_memory_mb.toFixed(0)}MB</span>
          </div>

          {/* Seed */}
          <div className="text-sm">
            <span className="text-gray-600">Seed: </span>
            <span className="font-mono text-gray-900">{metadata.seed_used}</span>
          </div>

          {/* Dimensions */}
          <div className="text-sm">
            <span className="text-gray-600">Dimensions: </span>
            <span className="font-medium">
              {metadata.actual_dimensions.width} × {metadata.actual_dimensions.height}
            </span>
          </div>

          {/* Waifu2x Enhancement Info */}
          {metadata.waifu2x_enhancement && (
            <div className="pt-3 border-t">
              <div className="flex items-center space-x-2 text-sm mb-2">
                <Sparkles className="h-4 w-4 text-purple-500" />
                <span className="font-medium text-gray-900">Waifu2x Enhancement</span>
                <span className={`badge ${metadata.waifu2x_enhancement.enhancement_applied ? 'badge-success' : 'badge-warning'}`}>
                  {metadata.waifu2x_enhancement.enhancement_applied ? 'Applied' : 'Failed'}
                </span>
              </div>
              
              {metadata.waifu2x_enhancement.enhancement_applied ? (
                <div className="space-y-1 text-xs text-gray-600">
                  <div>Method: {metadata.waifu2x_enhancement.method}</div>
                  <div>Processor: {metadata.waifu2x_enhancement.processor_type}</div>
                  <div>Time: {metadata.waifu2x_enhancement.processing_time.toFixed(1)}s</div>
                </div>
              ) : (
                <div className="text-xs text-red-600">
                  {metadata.waifu2x_enhancement.reason}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Download Button */}
      <button
        onClick={onDownload}
        className="btn-primary w-full"
      >
        <Download className="h-4 w-4 mr-2" />
        Download Image
      </button>

      {/* Zoom Modal */}
      {isZoomed && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 bg-black bg-opacity-75 flex items-center justify-center p-4"
          onClick={() => setIsZoomed(false)}
        >
          <motion.div
            initial={{ scale: 0.9 }}
            animate={{ scale: 1 }}
            exit={{ scale: 0.9 }}
            className="max-w-4xl max-h-full"
            onClick={(e) => e.stopPropagation()}
          >
            <img
              src={imageUrl}
              alt="Generated image"
              className="max-w-full max-h-full object-contain rounded-lg"
            />
          </motion.div>
        </motion.div>
      )}
    </div>
  )
}
