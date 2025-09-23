import { useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useDropzone } from 'react-dropzone'
import { Upload, Download, Wand2, RefreshCw, Image as ImageIcon, Sparkles } from 'lucide-react'
import toast from 'react-hot-toast'
import { DreamFastAPI } from '../services/api'
import { EnhancementFormData, Waifu2xResponse } from '../types/api'
import ImagePreview from '../components/ImagePreview'

const defaultFormData: EnhancementFormData = {
  image_file: null,
  method: 'noise_scale',
  noise_level: 1,
  scale: 2.0,
  style: 'art',
  tta: false,
}

export default function EnhancePage() {
  const [formData, setFormData] = useState<EnhancementFormData>(defaultFormData)
  const [isEnhancing, setIsEnhancing] = useState(false)
  const [enhancedResult, setEnhancedResult] = useState<Waifu2xResponse | null>(null)
  const [originalImageUrl, setOriginalImageUrl] = useState<string | null>(null)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setFormData(prev => ({ ...prev, image_file: file }))
      
      // Create preview URL
      const url = URL.createObjectURL(file)
      setOriginalImageUrl(url)
      
      toast.success('Image uploaded successfully')
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.webp', '.bmp']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
  })

  const handleFormChange = (field: keyof EnhancementFormData, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  const handleEnhance = async () => {
    if (!formData.image_file) {
      toast.error('Please upload an image first')
      return
    }

    setIsEnhancing(true)
    setEnhancedResult(null)

    try {
      // Convert file to base64
      const imageData = await DreamFastAPI.fileToBase64(formData.image_file)
      
      // Enhance image
      const result = await DreamFastAPI.enhanceImage({
        image_data: imageData,
        method: formData.method,
        noise_level: formData.noise_level,
        scale: formData.scale,
        style: formData.style,
        tta: formData.tta,
      })

      setEnhancedResult(result)
      toast.success('Image enhanced successfully!')
    } catch (error) {
      console.error('Enhancement failed:', error)
      toast.error(error instanceof Error ? error.message : 'Enhancement failed')
    } finally {
      setIsEnhancing(false)
    }
  }

  const handleDownload = () => {
    if (enhancedResult?.image_data) {
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
      const filename = `enhanced-${timestamp}.png`
      DreamFastAPI.downloadImage(enhancedResult.image_data, filename)
    }
  }

  const handleReset = () => {
    setFormData(defaultFormData)
    setEnhancedResult(null)
    if (originalImageUrl) {
      URL.revokeObjectURL(originalImageUrl)
      setOriginalImageUrl(null)
    }
  }

  const methods = [
    { value: 'noise_scale', label: 'Noise + Scale', description: 'Remove noise and upscale' },
    { value: 'edge_directed', label: 'Edge Directed', description: 'Preserve sharp edges' },
    { value: 'texture_synthesis', label: 'Texture Synthesis', description: 'Generate detailed textures' },
    { value: 'hybrid', label: 'Hybrid', description: 'Combination of methods' },
  ]

  const styles = [
    { value: 'art', label: 'Art', description: 'Best for artwork and illustrations' },
    { value: 'photo', label: 'Photo', description: 'Best for photographs' },
    { value: 'face', label: 'Face', description: 'Best for portraits and faces' },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Image Enhancement</h1>
          <p className="text-gray-600">Enhance and upscale images with AI-powered waifu2x</p>
        </div>
        <button onClick={handleReset} className="btn-outline">
          <RefreshCw className="h-4 w-4 mr-2" />
          Reset
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Upload and Settings */}
        <div className="space-y-6">
          {/* Image Upload */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-gray-900">Upload Image</h2>
            </div>
            <div className="card-body">
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
                  isDragActive
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-300 hover:border-primary-400'
                }`}
              >
                <input {...getInputProps()} />
                {formData.image_file ? (
                  <div className="space-y-4">
                    <div className="aspect-video bg-gray-100 rounded-lg overflow-hidden">
                      <img
                        src={originalImageUrl!}
                        alt="Uploaded"
                        className="w-full h-full object-cover"
                      />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">{formData.image_file.name}</p>
                      <p className="text-sm text-gray-600">
                        {(formData.image_file.size / 1024 / 1024).toFixed(2)} MB
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <Upload className="h-12 w-12 text-gray-400 mx-auto" />
                    <div>
                      <p className="text-lg font-medium text-gray-900">
                        {isDragActive ? 'Drop the image here' : 'Upload an image'}
                      </p>
                      <p className="text-sm text-gray-600">
                        Drag and drop or click to browse
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Enhancement Settings */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-gray-900">Enhancement Settings</h2>
            </div>
            <div className="card-body space-y-6">
              {/* Method */}
              <div>
                <label className="label">Enhancement Method</label>
                <div className="grid grid-cols-1 gap-3">
                  {methods.map((method) => (
                    <label key={method.value} className="flex items-start space-x-3 cursor-pointer">
                      <input
                        type="radio"
                        name="method"
                        value={method.value}
                        checked={formData.method === method.value}
                        onChange={(e) => handleFormChange('method', e.target.value)}
                        className="mt-1 h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300"
                      />
                      <div className="flex-1">
                        <div className="text-sm font-medium text-gray-900">{method.label}</div>
                        <div className="text-sm text-gray-600">{method.description}</div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>

              {/* Style */}
              <div>
                <label className="label">Style</label>
                <div className="grid grid-cols-1 gap-3">
                  {styles.map((style) => (
                    <label key={style.value} className="flex items-start space-x-3 cursor-pointer">
                      <input
                        type="radio"
                        name="style"
                        value={style.value}
                        checked={formData.style === style.value}
                        onChange={(e) => handleFormChange('style', e.target.value)}
                        className="mt-1 h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300"
                      />
                      <div className="flex-1">
                        <div className="text-sm font-medium text-gray-900">{style.label}</div>
                        <div className="text-sm text-gray-600">{style.description}</div>
                      </div>
                    </label>
                  ))}
                </div>
              </div>

              {/* Noise Level */}
              <div>
                <label className="label">
                  Noise Reduction Level: {formData.noise_level}
                </label>
                <input
                  type="range"
                  min="0"
                  max="3"
                  value={formData.noise_level}
                  onChange={(e) => handleFormChange('noise_level', parseInt(e.target.value))}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>None</span>
                  <span>Low</span>
                  <span>Medium</span>
                  <span>High</span>
                </div>
              </div>

              {/* Scale Factor */}
              <div>
                <label className="label">
                  Scale Factor: {formData.scale}x
                </label>
                <input
                  type="range"
                  min="1"
                  max="4"
                  step="0.5"
                  value={formData.scale}
                  onChange={(e) => handleFormChange('scale', parseFloat(e.target.value))}
                  className="w-full"
                />
                <div className="flex justify-between text-xs text-gray-500 mt-1">
                  <span>1x</span>
                  <span>2x</span>
                  <span>3x</span>
                  <span>4x</span>
                </div>
              </div>

              {/* TTA */}
              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="tta"
                  checked={formData.tta}
                  onChange={(e) => handleFormChange('tta', e.target.checked)}
                  className="h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
                />
                <label htmlFor="tta" className="ml-2 text-sm font-medium text-gray-700">
                  Enable TTA (Test Time Augmentation)
                </label>
              </div>
            </div>
          </div>

          {/* Enhance Button */}
          <div className="card">
            <div className="card-body">
              <button
                onClick={handleEnhance}
                disabled={!formData.image_file || isEnhancing}
                className="btn-primary w-full"
              >
                {isEnhancing ? (
                  <>
                    <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                    Enhancing...
                  </>
                ) : (
                  <>
                    <Wand2 className="h-4 w-4 mr-2" />
                    Enhance Image
                  </>
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Results */}
        <div className="space-y-6">
          {/* Original Image */}
          {formData.image_file && (
            <div className="card">
              <div className="card-header">
                <h2 className="text-lg font-semibold text-gray-900">Original Image</h2>
              </div>
              <div className="card-body">
                <div className="aspect-video bg-gray-100 rounded-lg overflow-hidden">
                  <img
                    src={originalImageUrl!}
                    alt="Original"
                    className="w-full h-full object-cover"
                  />
                </div>
                <div className="mt-4 text-sm text-gray-600">
                  <p>File: {formData.image_file.name}</p>
                  <p>Size: {(formData.image_file.size / 1024 / 1024).toFixed(2)} MB</p>
                </div>
              </div>
            </div>
          )}

          {/* Enhanced Result */}
          <AnimatePresence>
            {enhancedResult && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="card"
              >
                <div className="card-header">
                  <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                    <Sparkles className="h-5 w-5 mr-2 text-purple-500" />
                    Enhanced Image
                  </h2>
                </div>
                <div className="card-body">
                  <ImagePreview
                    imageData={enhancedResult.image_data}
                    metadata={enhancedResult.metadata}
                    onDownload={handleDownload}
                  />
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Placeholder */}
          {!enhancedResult && !formData.image_file && (
            <div className="card">
              <div className="card-body text-center py-12">
                <ImageIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No Image to Enhance</h3>
                <p className="text-gray-600">
                  Upload an image to get started with AI enhancement
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
