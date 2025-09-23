import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Download, RefreshCw, Play, Square, Image as ImageIcon, Settings, Wand2 } from 'lucide-react'
import toast from 'react-hot-toast'
import { DreamFastAPI } from '../services/api'
import { GenerationFormData, GenerationState, ModelInfo, ImageGenerationResponse } from '../types/api'
import GenerationForm from '../components/GenerationForm'
import ImagePreview from '../components/ImagePreview'
import GenerationProgress from '../components/GenerationProgress'
import ModelSelector from '../components/ModelSelector'

const defaultFormData: GenerationFormData = {
  prompt: '',
  negative_prompt: '',
  width: 512,
  height: 512,
  num_inference_steps: 20,
  guidance_scale: 7.0,
  seed: '',
  scheduler: 'DPM++ 2M',
  model_name: '',
  lora_scale: '1.5',
  enable_waifu2x: true,
  waifu2x_method: 'noise_scale',
  waifu2x_noise_level: 1,
  waifu2x_scale: 2.0,
  waifu2x_style: 'art',
  waifu2x_tta: false,
}

export default function GeneratePage() {
  const [formData, setFormData] = useState<GenerationFormData>(defaultFormData)
  const [generationState, setGenerationState] = useState<GenerationState>({
    isGenerating: false,
    progress: 0,
    currentStep: '',
    error: null,
    result: null,
  })
  const [availableModels, setAvailableModels] = useState<ModelInfo[]>([])
  const [selectedModel, setSelectedModel] = useState<ModelInfo | null>(null)
  const [showAdvanced, setShowAdvanced] = useState(false)

  // Load available models
  useEffect(() => {
    const loadModels = async () => {
      try {
        const response = await DreamFastAPI.getModels()
        const models = Object.values(response.models)
        setAvailableModels(models)
        
        // Set default model
        const fallbackModel = models.find(m => m.is_fallback) || models[0]
        if (fallbackModel) {
          setSelectedModel(fallbackModel)
          setFormData(prev => ({ ...prev, model_name: fallbackModel.name }))
        }
      } catch (error) {
        console.error('Failed to load models:', error)
        toast.error('Failed to load models')
      }
    }

    loadModels()
  }, [])

  // Handle form data changes
  const handleFormChange = (field: keyof GenerationFormData, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  // Handle model selection
  const handleModelSelect = (model: ModelInfo) => {
    setSelectedModel(model)
    setFormData(prev => ({ ...prev, model_name: model.name }))
    
    // Update recommended settings based on model
    if (model.architecture === 'sdxl') {
      setFormData(prev => ({
        ...prev,
        width: 1024,
        height: 1024,
        num_inference_steps: 28,
        guidance_scale: 4.0,
      }))
    } else if (model.architecture === 'vpred') {
      setFormData(prev => ({
        ...prev,
        width: 512,
        height: 512,
        num_inference_steps: 30,
        guidance_scale: 6.0,
        scheduler: 'Euler a',
      }))
    }
  }

  // Generate image
  const handleGenerate = async () => {
    if (!formData.prompt.trim()) {
      toast.error('Please enter a prompt')
      return
    }

    setGenerationState({
      isGenerating: true,
      progress: 0,
      currentStep: 'Starting generation...',
      error: null,
      result: null,
    })

    try {
      const request = {
        ...formData,
        seed: formData.seed ? parseInt(formData.seed) : undefined,
        lora_scale: formData.lora_scale ? parseFloat(formData.lora_scale) : undefined,
      }

      const result = await DreamFastAPI.generateImage(request)
      
      setGenerationState({
        isGenerating: false,
        progress: 100,
        currentStep: 'Generation complete!',
        error: null,
        result,
      })

      toast.success('Image generated successfully!')
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Generation failed'
      setGenerationState({
        isGenerating: false,
        progress: 0,
        currentStep: '',
        error: errorMessage,
        result: null,
      })
      toast.error(errorMessage)
    }
  }

  // Stream generation
  const handleStreamGenerate = async () => {
    if (!formData.prompt.trim()) {
      toast.error('Please enter a prompt')
      return
    }

    setGenerationState({
      isGenerating: true,
      progress: 0,
      currentStep: 'Initializing...',
      error: null,
      result: null,
    })

    try {
      const request = {
        ...formData,
        seed: formData.seed ? parseInt(formData.seed) : undefined,
        lora_scale: formData.lora_scale ? parseFloat(formData.lora_scale) : undefined,
      }

      await DreamFastAPI.generateImageStream(request, (progress) => {
        setGenerationState(prev => ({
          ...prev,
          currentStep: progress.message || 'Processing...',
          progress: progress.status === 'starting' ? 10 : 
                   progress.status === 'inference_complete' ? 70 :
                   progress.status === 'waifu2x_complete' ? 90 : 100,
        }))

        if (progress.status === 'complete' && progress.success) {
          setGenerationState(prev => ({
            ...prev,
            isGenerating: false,
            progress: 100,
            currentStep: 'Generation complete!',
            result: progress,
          }))
          toast.success('Image generated successfully!')
        } else if (progress.status === 'error') {
          setGenerationState(prev => ({
            ...prev,
            isGenerating: false,
            progress: 0,
            currentStep: '',
            error: progress.error || 'Generation failed',
          }))
          toast.error(progress.error || 'Generation failed')
        }
      })
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Streaming generation failed'
      setGenerationState({
        isGenerating: false,
        progress: 0,
        currentStep: '',
        error: errorMessage,
        result: null,
      })
      toast.error(errorMessage)
    }
  }

  // Download image
  const handleDownload = () => {
    if (generationState.result?.image_data) {
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
      const filename = `dreamfast-${timestamp}.png`
      DreamFastAPI.downloadImage(generationState.result.image_data, filename)
    }
  }

  // Generate new random seed
  const handleRandomSeed = () => {
    const randomSeed = Math.floor(Math.random() * 1000000).toString()
    setFormData(prev => ({ ...prev, seed: randomSeed }))
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Generate Images</h1>
          <p className="text-gray-600">Create stunning AI artwork with Stable Diffusion</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="btn-outline"
          >
            <Settings className="h-4 w-4 mr-2" />
            {showAdvanced ? 'Hide' : 'Show'} Advanced
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Generation Form */}
        <div className="lg:col-span-2 space-y-6">
          {/* Model Selection */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-gray-900">Model Selection</h2>
            </div>
            <div className="card-body">
              <ModelSelector
                models={availableModels}
                selectedModel={selectedModel}
                onModelSelect={handleModelSelect}
              />
            </div>
          </div>

          {/* Generation Form */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-gray-900">Generation Settings</h2>
            </div>
            <div className="card-body">
              <GenerationForm
                formData={formData}
                onChange={handleFormChange}
                selectedModel={selectedModel}
                showAdvanced={showAdvanced}
                onRandomSeed={handleRandomSeed}
              />
            </div>
          </div>

          {/* Generation Controls */}
          <div className="card">
            <div className="card-body">
              <div className="flex flex-col sm:flex-row gap-4">
                <button
                  onClick={handleGenerate}
                  disabled={generationState.isGenerating}
                  className="btn-primary flex-1"
                >
                  {generationState.isGenerating ? (
                    <>
                      <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                      Generating...
                    </>
                  ) : (
                    <>
                      <Play className="h-4 w-4 mr-2" />
                      Generate
                    </>
                  )}
                </button>
                <button
                  onClick={handleStreamGenerate}
                  disabled={generationState.isGenerating}
                  className="btn-outline flex-1"
                >
                  {generationState.isGenerating ? (
                    <>
                      <Square className="h-4 w-4 mr-2" />
                      Stop
                    </>
                  ) : (
                    <>
                      <Wand2 className="h-4 w-4 mr-2" />
                      Stream Generate
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Results Panel */}
        <div className="space-y-6">
          {/* Generation Progress */}
          <AnimatePresence>
            {generationState.isGenerating && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
              >
                <GenerationProgress
                  progress={generationState.progress}
                  currentStep={generationState.currentStep}
                  error={generationState.error}
                />
              </motion.div>
            )}
          </AnimatePresence>

          {/* Image Preview */}
          {generationState.result && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="card"
            >
              <div className="card-header">
                <h2 className="text-lg font-semibold text-gray-900 flex items-center">
                  <ImageIcon className="h-5 w-5 mr-2" />
                  Generated Image
                </h2>
              </div>
              <div className="card-body">
                <ImagePreview
                  imageData={generationState.result.image_data}
                  metadata={generationState.result.metadata}
                  onDownload={handleDownload}
                />
              </div>
            </motion.div>
          )}

          {/* Placeholder when no image */}
          {!generationState.result && !generationState.isGenerating && (
            <div className="card">
              <div className="card-body text-center py-12">
                <ImageIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No Image Generated</h3>
                <p className="text-gray-600">
                  Enter a prompt and click generate to create your first image
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
