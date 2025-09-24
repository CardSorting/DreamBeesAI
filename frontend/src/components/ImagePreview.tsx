import { useState } from 'react'
import { Download, Maximize, Info, Clock, Zap } from 'lucide-react'
import { Waifu2xEnhancement } from '../types/api'

interface ImagePreviewProps {
  imageData: string
  metadata: Waifu2xEnhancement
  onDownload: () => void
}

export default function ImagePreview({ imageData, metadata, onDownload }: ImagePreviewProps) {
  const [isFullscreen, setIsFullscreen] = useState(false)

  const toggleFullscreen = () => {
    setIsFullscreen(!isFullscreen)
  }

  const formatTime = (time: number) => {
    return `${(time / 1000).toFixed(2)}s`
  }

  return (
    <div className="space-y-4">
      {/* Image Display */}
      <div className="relative group">
        <div className="aspect-video bg-gray-100 rounded-lg overflow-hidden">
          <img
            src={`data:image/png;base64,${imageData}`}
            alt="Enhanced"
            className="w-full h-full object-contain"
          />
        </div>
        
        {/* Overlay Controls */}
        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <div className="flex space-x-2">
            <button
              onClick={toggleFullscreen}
              className="p-2 bg-black/50 text-white rounded-lg hover:bg-black/70 transition-colors"
              title="View fullscreen"
            >
              <Maximize className="h-4 w-4" />
            </button>
            <button
              onClick={onDownload}
              className="p-2 bg-black/50 text-white rounded-lg hover:bg-black/70 transition-colors"
              title="Download image"
            >
              <Download className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Metadata */}
      <div className="bg-gray-50 rounded-lg p-4">
        <div className="flex items-center mb-3">
          <Info className="h-4 w-4 mr-2 text-gray-600" />
          <h3 className="text-sm font-medium text-gray-900">Enhancement Details</h3>
        </div>
        
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-gray-600">Method:</span>
            <span className="ml-2 font-medium text-gray-900 capitalize">
              {metadata.method.replace('_', ' ')}
            </span>
          </div>
          
          <div>
            <span className="text-gray-600">Processing Time:</span>
            <span className="ml-2 font-medium text-gray-900 flex items-center">
              <Clock className="h-3 w-3 mr-1" />
              {formatTime(metadata.processing_time)}
            </span>
          </div>
          
          <div className="col-span-2">
            <span className="text-gray-600">Status:</span>
            <span className={`ml-2 font-medium flex items-center ${
              metadata.enhancement_applied ? 'text-green-600' : 'text-yellow-600'
            }`}>
              <Zap className="h-3 w-3 mr-1" />
              {metadata.enhancement_applied ? 'Enhanced' : 'Skipped'}
            </span>
          </div>
          
          {metadata.processor_type && (
            <div className="col-span-2">
              <span className="text-gray-600">Processor:</span>
              <span className="ml-2 font-medium text-gray-900">
                {metadata.processor_type}
              </span>
            </div>
          )}
          
          {metadata.reason && (
            <div className="col-span-2">
              <span className="text-gray-600">Reason:</span>
              <span className="ml-2 text-gray-700">{metadata.reason}</span>
            </div>
          )}
        </div>
      </div>

      {/* Download Button */}
      <button
        onClick={onDownload}
        className="btn-primary w-full"
      >
        <Download className="h-4 w-4 mr-2" />
        Download Enhanced Image
      </button>

      {/* Fullscreen Modal */}
      {isFullscreen && (
        <div 
          className="fixed inset-0 bg-black/90 z-50 flex items-center justify-center p-4"
          onClick={toggleFullscreen}
        >
          <div className="relative max-w-full max-h-full">
            <img
              src={`data:image/png;base64,${imageData}`}
              alt="Enhanced (Fullscreen)"
              className="max-w-full max-h-full object-contain"
              onClick={(e) => e.stopPropagation()}
            />
            <button
              onClick={toggleFullscreen}
              className="absolute top-4 right-4 p-2 bg-black/50 text-white rounded-lg hover:bg-black/70 transition-colors"
            >
              <Maximize className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
