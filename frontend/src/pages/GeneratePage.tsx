import { useState, useEffect } from 'react'
import { Download, Sparkles, RefreshCw, Square, Monitor, Smartphone, Maximize, ChevronDown, ChevronUp, Save } from 'lucide-react'
import toast from 'react-hot-toast'
import { DreamFastAPI } from '../services/api'
import { GenerationFormData, ModelInfo, LoRAModel } from '../types/api'
import { sessionManager } from '../services/session'
import ModelSelector from '../components/ModelSelector'
import LoRAModelSelector from '../components/LoRAModelSelector'

const defaultFormData: GenerationFormData = {
  prompt: '',
  negative_prompt: 'blurry, low quality, distorted, ugly, bad anatomy, bad proportions, extra limbs, missing limbs, deformed, disfigured, poorly drawn, poorly rendered, amateur, worst quality, low resolution, pixelated, jpeg artifacts, watermark, signature, text, cropped, out of frame',
  width: 512,
  height: 512,
  num_inference_steps: 20,
  guidance_scale: 7.0,
  seed: '',
  scheduler: 'DPM++ 2M',
  model_name: '',
  lora_scale: '1.5',
  additional_lora_model: '',
  additional_lora_scale: '1.0',
}

export default function GeneratePage() {
  const [formData, setFormData] = useState<GenerationFormData>(defaultFormData)
  const [isGenerating, setIsGenerating] = useState(false)
  const [progress, setProgress] = useState(0)
  const [currentStep, setCurrentStep] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<any>(null)
  const [availableModels, setAvailableModels] = useState<ModelInfo[]>([])
  const [selectedModel, setSelectedModel] = useState<ModelInfo | null>(null)
  const [availableLoRAModels, setAvailableLoRAModels] = useState<LoRAModel[]>([])
  const [selectedLoRA, setSelectedLoRA] = useState<LoRAModel | null>(null)
  const [showNegativePrompt, setShowNegativePrompt] = useState(false)
  const [progressInterval, setProgressInterval] = useState<number | null>(null)
  const [savedImageUrl, setSavedImageUrl] = useState<string | null>(null)

  // Load form data from session preferences
  const loadFormDataFromSession = (): GenerationFormData => {
    const preferences = sessionManager.getPreferences()
    if (!preferences) return defaultFormData

    return {
      ...defaultFormData,
      width: preferences.defaultWidth,
      height: preferences.defaultHeight,
      num_inference_steps: preferences.defaultSteps,
      guidance_scale: preferences.defaultCfg,
      scheduler: preferences.defaultScheduler,
      lora_scale: preferences.defaultLoraScale.toString(),
      model_name: preferences.defaultModel || '',
    }
  }

  // Save current form data as preferences
  const saveFormDataAsPreferences = async () => {
    try {
      await Promise.all([
        sessionManager.setPreference('defaultWidth', formData.width),
        sessionManager.setPreference('defaultHeight', formData.height),
        sessionManager.setPreference('defaultSteps', formData.num_inference_steps),
        sessionManager.setPreference('defaultCfg', formData.guidance_scale),
        sessionManager.setPreference('defaultScheduler', formData.scheduler),
        sessionManager.setPreference('defaultLoraScale', parseFloat(formData.lora_scale)),
        sessionManager.setPreference('defaultModel', formData.model_name),
      ])
      console.log('✅ Saved form data as preferences')
    } catch (error) {
      console.error('❌ Failed to save preferences:', error)
    }
  }

  // Load available models and initialize form with session preferences
  useEffect(() => {
    const loadModels = async () => {
      try {
        const response = await DreamFastAPI.getModels()
        const models = Object.values(response.models)
        setAvailableModels(models)
        
        // Initialize form with session preferences
        const sessionFormData = loadFormDataFromSession()
        setFormData(sessionFormData)
        
        // Set default model
        const fallbackModel = models.find(m => m.is_fallback) || models[0]
        if (fallbackModel) {
          setSelectedModel(fallbackModel)
          // Use session model preference if available, otherwise use fallback
          const preferredModel = sessionFormData.model_name 
            ? models.find(m => m.name === sessionFormData.model_name) || fallbackModel
            : fallbackModel
          setSelectedModel(preferredModel)
          setFormData(prev => ({ ...prev, model_name: preferredModel.name }))
        }
      } catch (error) {
        console.error('Failed to load models:', error)
        toast.error('Failed to load models')
      }
    }

    loadModels()
  }, [])

  // Load available LoRA models
  useEffect(() => {
    const loadLoRAModels = async () => {
      try {
        // For now, we'll use a mock list of LoRA models
        // In the future, this could be loaded from an API endpoint
        const mockLoRAModels: LoRAModel[] = [
          {
            name: 'add-detail-xl',
            path: '/model/NOOBAIXL/LoRA/add-detail-xl.safetensors',
            trigger_word: 'add-detail',
            description: 'Enhances detail and sharpness in SDXL images',
            scale_range: { min: -3.0, max: 3.0, default: 1.5 }
          },
          // Add more LoRA models here as they become available
        ]
        setAvailableLoRAModels(mockLoRAModels)
      } catch (error) {
        console.error('Failed to load LoRA models:', error)
        toast.error('Failed to load LoRA models')
      }
    }

    loadLoRAModels()
  }, [])

  // Handle form data changes
  const handleFormChange = (field: keyof GenerationFormData, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  // Handle model selection
  const handleModelSelect = (model: ModelInfo) => {
    setSelectedModel(model)
    setFormData(prev => ({ ...prev, model_name: model.name }))
  }

  // Handle LoRA model selection
  const handleLoRASelect = (lora: LoRAModel | null) => {
    setSelectedLoRA(lora)
    
    if (lora) {
      // Add trigger word to prompt if not already present
      const triggerWord = lora.trigger_word
      const currentPrompt = formData.prompt
      
      if (!currentPrompt.toLowerCase().includes(triggerWord.toLowerCase())) {
        const newPrompt = currentPrompt ? `${currentPrompt}, ${triggerWord}` : triggerWord
        setFormData(prev => ({ 
          ...prev, 
          additional_lora_model: lora.name,
          prompt: newPrompt
        }))
        toast.success(`Added trigger word "${triggerWord}" to prompt`)
      } else {
        setFormData(prev => ({ ...prev, additional_lora_model: lora.name }))
      }
    } else {
      setFormData(prev => ({ ...prev, additional_lora_model: '' }))
    }
  }

  // Handle model favorite toggle
  const handleModelToggleFavorite = (model: ModelInfo) => {
    setAvailableModels(prev => 
      prev.map(m => 
        m.name === model.name 
          ? { ...m, is_favorite: !m.is_favorite }
          : m
      )
    )
    toast.success(
      model.is_favorite 
        ? `Removed ${model.name} from favorites` 
        : `Added ${model.name} to favorites`
    )
  }

  // Handle LoRA favorite toggle
  const handleLoRAToggleFavorite = (lora: LoRAModel) => {
    setAvailableLoRAModels(prev => 
      prev.map(l => 
        l.name === lora.name 
          ? { ...l, is_favorite: !l.is_favorite }
          : l
      )
    )
    toast.success(
      lora.is_favorite 
        ? `Removed ${lora.name} from favorites` 
        : `Added ${lora.name} to favorites`
    )
  }

  // Generate image
  const handleGenerate = async () => {
    if (!formData.prompt.trim()) {
      toast.error('Please enter a prompt')
      return
    }

    setIsGenerating(true)
    setProgress(1) // Start with 1% to show something is happening
    setCurrentStep('Starting generation...')
    setError(null)
    setResult(null)

    // Clear any existing progress interval
    if (progressInterval) {
      clearInterval(progressInterval)
      setProgressInterval(null)
    }

    // Start a fallback progress simulation in case streaming doesn't work properly
    const fallbackInterval = setInterval(() => {
      setProgress(prev => {
        if (prev < 90 && isGenerating) {
          return Math.min(prev + Math.random() * 2, 90)
        }
        return prev
      })
    }, 500)
    setProgressInterval(fallbackInterval)

    try {
      const request = {
        ...formData,
        seed: formData.seed ? parseInt(formData.seed) : undefined,
        lora_scale: formData.lora_scale ? parseFloat(formData.lora_scale) : undefined,
        lora_model: selectedLoRA?.name || undefined,
        lora_trigger_word: selectedLoRA?.trigger_word || undefined,
        return_image: true,
        return_metadata: true,
      }

      await DreamFastAPI.generateImageStream(request, (progress) => {
        setCurrentStep(progress.message || 'Processing...')
        
        // Better progress tracking based on status
        switch (progress.status) {
          case 'starting':
            // Clear fallback interval and start proper progress tracking
            if (progressInterval) {
              clearInterval(progressInterval)
            }
            setProgress(5)
            // Start a progress simulation during inference
            const interval = setInterval(() => {
              setProgress(prev => {
                if (prev < 90) {
                  return Math.min(prev + Math.random() * 3, 90)
                }
                return prev
              })
            }, 200)
            setProgressInterval(interval)
            break
          case 'inference_complete':
            // Clear the simulation interval
            if (progressInterval) {
              clearInterval(progressInterval)
              setProgressInterval(null)
            }
            setProgress(95)
            break
          case 'complete':
            setProgress(100)
            break
          case 'error':
            // Clear interval on error
            if (progressInterval) {
              clearInterval(progressInterval)
              setProgressInterval(null)
            }
            setProgress(0)
            break
          default:
            setProgress(10)
        }

        if (progress.status === 'complete' && progress.success) {
          setIsGenerating(false)
          setProgress(100)
          setCurrentStep('Generation complete!')
          setResult(progress)
          toast.success('Image generated successfully!')
          
          // Save current form data as preferences and refresh session history
          saveFormDataAsPreferences()
          sessionManager.refreshHistory()
        } else if (progress.status === 'error') {
          setIsGenerating(false)
          setProgress(0)
          setCurrentStep('')
          setError(progress.error || 'Generation failed')
          toast.error(progress.error || 'Generation failed')
        }
      })
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Generation failed'
      setIsGenerating(false)
      setProgress(0)
      setCurrentStep('')
      setError(errorMessage)
      
      // Clear any existing progress interval
      if (progressInterval) {
        clearInterval(progressInterval)
        setProgressInterval(null)
      }
      
      toast.error(errorMessage)
    }
  }

  // Download image
  const handleDownload = () => {
    if (result?.image_data) {
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
      const filename = `dreamfast-${timestamp}.png`
      DreamFastAPI.downloadImage(result.image_data, filename)
    }
  }

  // Save image to public directory
  const handleSaveToGallery = async () => {
    if (result?.image_data) {
      const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
      const filename = `dreamfast-${timestamp}.png`
      
      try {
        const saveResult = await DreamFastAPI.saveImageToPublic(result.image_data, filename)
        
        if (saveResult.success && saveResult.url) {
          setSavedImageUrl(saveResult.url)
          toast.success('Image saved to gallery!')
        } else {
          toast.error(saveResult.error || 'Failed to save image')
        }
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Failed to save image'
        toast.error(errorMessage)
      }
    }
  }

  // Generate new random seed
  const handleRandomSeed = () => {
    const randomSeed = Math.floor(Math.random() * 1000000).toString()
    setFormData(prev => ({ ...prev, seed: randomSeed }))
  }

  // Reset for new generation
  const handleNewGeneration = () => {
    setResult(null)
    setError(null)
    setProgress(0)
    setCurrentStep('')
    setSavedImageUrl(null)
    
    // Clear any existing progress interval
    if (progressInterval) {
      clearInterval(progressInterval)
      setProgressInterval(null)
    }
  }

  // Cleanup interval on unmount
  useEffect(() => {
    return () => {
      if (progressInterval) {
        clearInterval(progressInterval)
      }
    }
  }, [progressInterval])

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-6xl mx-auto px-4">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Generate Images</h1>
          <p className="text-gray-600">Create stunning AI artwork with Stable Diffusion</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column - Form */}
          <div className="space-y-6">
            {/* Model Selection */}
            <div className="card">
              <div className="card-header">
                <h2 className="text-lg font-semibold text-gray-900">Model</h2>
              </div>
              <div className="card-body">
                <ModelSelector
                  models={availableModels}
                  selectedModel={selectedModel}
                  onModelSelect={handleModelSelect}
                  onToggleFavorite={handleModelToggleFavorite}
                  compact={true}
                />
              </div>
            </div>

            {/* Prompt */}
            <div className="card">
              <div className="card-header">
                <h2 className="text-lg font-semibold text-gray-900">Prompt</h2>
              </div>
              <div className="card-body">
                <textarea
                  value={formData.prompt}
                  onChange={(e) => handleFormChange('prompt', e.target.value)}
                  placeholder="A beautiful landscape with mountains and a lake, digital art, highly detailed..."
                  className="input min-h-[120px] resize-none"
                  rows={4}
                />
              </div>
            </div>

            {/* Negative Prompt */}
            <div className="card">
              <div className="card-header">
                <button
                  onClick={() => setShowNegativePrompt(!showNegativePrompt)}
                  className="flex items-center justify-between w-full text-left"
                >
                  <h2 className="text-lg font-semibold text-gray-900">Negative Prompt (Auto-filled)</h2>
                  {showNegativePrompt ? (
                    <ChevronUp className="h-5 w-5 text-gray-400" />
                  ) : (
                    <ChevronDown className="h-5 w-5 text-gray-400" />
                  )}
                </button>
              </div>
              {showNegativePrompt && (
                <div className="card-body">
                  <textarea
                    value={formData.negative_prompt}
                    onChange={(e) => handleFormChange('negative_prompt', e.target.value)}
                    placeholder="blurry, low quality, distorted..."
                    className="input min-h-[80px] resize-none"
                    rows={2}
                  />
                  <p className="text-xs text-gray-500 mt-2">
                    Common negative terms are pre-filled to improve image quality. You can modify or clear them.
                  </p>
                </div>
              )}
            </div>

            {/* Basic Settings */}
            <div className="card">
              <div className="card-header">
                <h2 className="text-lg font-semibold text-gray-900">Settings</h2>
              </div>
              <div className="card-body space-y-4">
                <div>
                  <label className="label">Image Size</label>
                  <div className="grid grid-cols-2 gap-2">
                    {[
                      { label: '512×512', width: 512, height: 512, icon: Square, description: 'Small Square' },
                      { label: '768×768', width: 768, height: 768, icon: Square, description: 'Medium Square' },
                      { label: '1024×1024', width: 1024, height: 1024, icon: Square, description: 'Large Square' },
                      { label: '512×768', width: 512, height: 768, icon: Smartphone, description: 'Portrait' },
                      { label: '768×512', width: 768, height: 512, icon: Monitor, description: 'Landscape' },
                      { label: '1024×768', width: 1024, height: 768, icon: Maximize, description: 'Wide Screen' },
                    ].map((size) => {
                      const IconComponent = size.icon
                      return (
                        <button
                          key={size.label}
                          onClick={() => {
                            handleFormChange('width', size.width)
                            handleFormChange('height', size.height)
                          }}
                          className={`px-3 py-2 text-sm rounded border flex items-center justify-center space-x-2 ${
                            formData.width === size.width && formData.height === size.height
                              ? 'bg-primary-100 text-primary-800 border-primary-300'
                              : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
                          }`}
                          title={size.description}
                        >
                          <IconComponent className="h-4 w-4" />
                          <span>{size.label}</span>
                        </button>
                      )
                    })}
                  </div>
                </div>
                
                <div>
                  <label className="label">Steps</label>
                  <div className="grid grid-cols-3 gap-2">
                    {[
                      { label: 'Fast (15)', value: 15, description: 'Quick generation' },
                      { label: 'Balanced (20)', value: 20, description: 'Good quality/speed' },
                      { label: 'Quality (30)', value: 30, description: 'Higher quality' },
                    ].map((preset) => (
                      <button
                        key={preset.label}
                        onClick={() => handleFormChange('num_inference_steps', preset.value)}
                        className={`px-3 py-2 text-sm rounded border ${
                          formData.num_inference_steps === preset.value
                            ? 'bg-primary-100 text-primary-800 border-primary-300'
                            : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
                        }`}
                        title={preset.description}
                      >
                        {preset.label}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="label">CFG Scale</label>
                  <div className="grid grid-cols-3 gap-2">
                    {[
                      { label: 'Creative (4)', value: 4.0, description: 'More creative freedom' },
                      { label: 'Balanced (7)', value: 7.0, description: 'Good balance' },
                      { label: 'Precise (10)', value: 10.0, description: 'Follows prompt closely' },
                    ].map((preset) => (
                      <button
                        key={preset.label}
                        onClick={() => handleFormChange('guidance_scale', preset.value)}
                        className={`px-3 py-2 text-sm rounded border ${
                          formData.guidance_scale === preset.value
                            ? 'bg-primary-100 text-primary-800 border-primary-300'
                            : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
                        }`}
                        title={preset.description}
                      >
                        {preset.label}
                      </button>
                    ))}
                  </div>
                </div>

                {/* LoRA Settings */}
                {selectedModel?.architecture === 'sdxl' && (
                  <div className="space-y-4">
                    <div>
                      <label className="label">Built-in LoRA Scale (add-detail-xl)</label>
                      <div className="grid grid-cols-3 gap-2">
                        {[
                          { label: 'Subtle (0.5)', value: 0.5, description: 'Light detail boost' },
                          { label: 'Balanced (1.5)', value: 1.5, description: 'Good detail boost' },
                          { label: 'Strong (3.0)', value: 3.0, description: 'Maximum detail boost' },
                        ].map((preset) => (
                          <button
                            key={preset.label}
                            onClick={() => handleFormChange('lora_scale', preset.value.toString())}
                            className={`px-3 py-2 text-sm rounded border ${
                              parseFloat(formData.lora_scale) === preset.value
                                ? 'bg-primary-100 text-primary-800 border-primary-300'
                                : 'bg-white text-gray-700 border-gray-300 hover:bg-gray-50'
                            }`}
                            title={preset.description}
                          >
                            {preset.label}
                          </button>
                        ))}
                      </div>
                    </div>

                    <div>
                      <label className="label">Additional LoRA Model</label>
                      <LoRAModelSelector
                        loraModels={availableLoRAModels}
                        selectedLoRA={selectedLoRA}
                        onLoRASelect={handleLoRASelect}
                        onToggleFavorite={handleLoRAToggleFavorite}
                        builtInLoRAName="add-detail-xl"
                      />
                      {selectedLoRA && (
                        <div className="mt-4">
                          <label className="label">Additional LoRA Scale</label>
                          <input
                            type="range"
                            min="0.1"
                            max="2.0"
                            step="0.1"
                            value={formData.additional_lora_scale}
                            onChange={(e) => handleFormChange('additional_lora_scale', e.target.value)}
                            className="w-full"
                          />
                          <div className="flex justify-between text-xs text-gray-500 mt-1">
                            <span>0.1</span>
                            <span className="font-medium">{formData.additional_lora_scale}</span>
                            <span>2.0</span>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                <div>
                  <label className="label">Seed (Optional)</label>
                  <div className="flex gap-2">
                    <input
                      type="number"
                      value={formData.seed}
                      onChange={(e) => handleFormChange('seed', e.target.value)}
                      placeholder="Empty for random"
                      className="input flex-1"
                    />
                    <button
                      onClick={handleRandomSeed}
                      className="btn-outline px-3"
                      title="Generate random seed"
                    >
                      <RefreshCw className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {/* Generate Button */}
            <div className="card">
              <div className="card-body">
                <button
                  onClick={handleGenerate}
                  disabled={isGenerating || !formData.prompt.trim()}
                  className="btn-primary w-full text-lg py-3"
                >
                  {isGenerating ? (
                    <>
                      <RefreshCw className="h-5 w-5 mr-2 animate-spin" />
                      Generating... {Math.round(progress)}%
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-5 w-5 mr-2" />
                      Generate Image
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Progress */}
            {isGenerating && (
              <div className="card">
                <div className="card-body">
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>{currentStep}</span>
                      <span>{Math.round(progress)}%</span>
                    </div>
                    <div className="progress-bar">
                      <div 
                        className="progress-fill bg-primary-500"
                        style={{ width: `${progress}%` }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Error */}
            {error && (
              <div className="card border-red-200 bg-red-50">
                <div className="card-body">
                  <p className="text-red-800">{error}</p>
                </div>
              </div>
            )}
          </div>

          {/* Right Column - Results */}
          <div className="space-y-6">
            {result && result.image_data ? (
              <div className="card">
                <div className="card-header">
                  <h2 className="text-lg font-semibold text-gray-900">Generated Image</h2>
                </div>
                <div className="card-body">
                  <div className="space-y-4">
                    <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden">
                      <img
                        src={DreamFastAPI.createImageUrl(result.image_data)}
                        alt="Generated image"
                        className="w-full h-full object-contain"
                      />
                    </div>
                    
                    {savedImageUrl && (
                      <div className="bg-green-50 border border-green-200 rounded-lg p-3 mb-4">
                        <div className="flex items-center text-green-800">
                          <Save className="h-4 w-4 mr-2" />
                          <span className="text-sm font-medium">Image saved to gallery!</span>
                        </div>
                        <a 
                          href={savedImageUrl} 
                          target="_blank" 
                          rel="noopener noreferrer"
                          className="text-xs text-green-600 hover:text-green-800 underline"
                        >
                          View in gallery
                        </a>
                      </div>
                    )}
                    
                    <div className="flex gap-2">
                      <button
                        onClick={handleDownload}
                        className="btn-primary flex-1"
                      >
                        <Download className="h-4 w-4 mr-2" />
                        Download
                      </button>
                      <button
                        onClick={handleSaveToGallery}
                        className={`flex-1 ${
                          savedImageUrl 
                            ? 'bg-green-100 text-green-800 border-green-300 hover:bg-green-200' 
                            : 'btn-outline'
                        }`}
                        title="Save to gallery for later viewing"
                      >
                        <Save className="h-4 w-4 mr-2" />
                        {savedImageUrl ? 'Saved to Gallery' : 'Save to Gallery'}
                      </button>
                      <button
                        onClick={handleNewGeneration}
                        className="btn-outline flex-1"
                      >
                        <Sparkles className="h-4 w-4 mr-2" />
                        New Image
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="card">
                <div className="card-body">
                  <div className="aspect-square bg-gray-100 rounded-lg flex items-center justify-center">
                    <div className="text-center text-gray-500">
                      <Sparkles className="h-12 w-12 mx-auto mb-2 opacity-50" />
                      <p>Your generated image will appear here</p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
