import { useState, useEffect } from 'react'
import { Download, Sparkles, RefreshCw, Square, Monitor, Smartphone, Maximize, ChevronDown, ChevronUp, Save, Clock, CheckCircle, AlertCircle, Zap, Brain, Palette, Activity } from 'lucide-react'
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
  const [currentPhase, setCurrentPhase] = useState<string>('')
  const [totalSteps, setTotalSteps] = useState<number>(0)
  const [completedSteps, setCompletedSteps] = useState<number>(0)
  const [elapsedTime, setElapsedTime] = useState<number>(0)
  const [startTime, setStartTime] = useState<number | null>(null)
  const [currentTaskId, setCurrentTaskId] = useState<string | null>(null)
  const [queueStats, setQueueStats] = useState<{active_tasks: number, pending_tasks: number, total_queued: number} | null>(null)
  const [submittedTasks, setSubmittedTasks] = useState<string[]>([])
  const [showSubmissionFeedback, setShowSubmissionFeedback] = useState(false)


  // Helper function to format time remaining
  const formatTimeRemaining = (seconds: number): string => {
    if (seconds < 60) {
      return `${Math.round(seconds)}s`
    } else {
      const minutes = Math.floor(seconds / 60)
      const remainingSeconds = Math.round(seconds % 60)
      return `${minutes}m ${remainingSeconds}s`
    }
  }

  // Helper function removed - using OpenAI-compatible synchronous API

  // Function to generate image using async task submission
  const generateImageAsync = async () => {
    try {
      // Only set generating state for UI feedback, but allow multiple submissions
      const wasGenerating = isGenerating
      if (!wasGenerating) {
        setIsGenerating(true)
        setError(null)
        setResult(null)
        
        // Reset progress states and start timer
        setProgress(0)
        setCurrentStep('')
        setCurrentPhase('')
        setTotalSteps(0)
        setCompletedSteps(0)
        setElapsedTime(0)
        setStartTime(Date.now())
      }
      
      // Show brief submission feedback
      setShowSubmissionFeedback(true)
      setTimeout(() => setShowSubmissionFeedback(false), 2000) // Hide after 2 seconds
      
      // Submit task asynchronously (non-blocking)
      const taskResponse = await DreamFastAPI.submitGenerationTask({
        model: selectedModel?.name || 'dreamfast-sdxl-1.0',
        prompt: formData.prompt,
        negative_prompt: formData.negative_prompt || undefined,
        n: 1,
        size: `${formData.width}x${formData.height}`,
        response_format: 'b64_json',
        quality: 'standard',
        user: 'web-interface',
        num_inference_steps: formData.num_inference_steps,
        guidance_scale: formData.guidance_scale,
        seed: formData.seed ? parseInt(formData.seed) : undefined,
        scheduler: formData.scheduler,
        lora_scale: parseFloat(formData.lora_scale),
        additional_lora_model: selectedLoRA?.name || undefined,
        additional_lora_scale: selectedLoRA ? parseFloat(formData.additional_lora_scale) : undefined
      })
      
      const taskId = taskResponse.task_id
      setCurrentTaskId(taskId)
      setSubmittedTasks(prev => [...prev, taskId])
      console.log(`Task submitted with ID: ${taskId}`)
      toast.success('Generation task submitted! Processing in background...')
      
      // Update queue stats
      await updateQueueStats()
      
      // Only start polling if this is the first task or if no task is currently being tracked
      if (!wasGenerating) {
        await pollTaskStatus(taskId)
      }
      
    } catch (error) {
      console.error('Failed to submit task:', error)
      setError(error instanceof Error ? error.message : 'Failed to submit generation task')
      toast.error('Failed to submit generation task')
      setIsGenerating(false)
    }
  }

  // Function to poll task status until completion
  const pollTaskStatus = async (taskId: string) => {
    const maxPollTime = 10 * 60 * 1000 // 10 minutes
    const pollInterval = 2000 // 2 seconds
    const startTime = Date.now()
    
    const poll = async () => {
      try {
        const status = await DreamFastAPI.getTaskStatus(taskId)
        
        // Update progress and status
        if (status.progress !== undefined) {
          setProgress(status.progress)
        }
        
        if (status.message) {
          setCurrentStep(status.message)
        }
        
        // Set current phase based on task state
        if (status.state === 'STARTED') {
          setCurrentPhase('processing')
        } else if (status.state === 'PENDING') {
          setCurrentPhase('')
        }
        
        // Check if task is complete
        if (status.state === 'SUCCESS' && status.result) {
          const result = status.result
          
          // Set the result
          setResult({
            image_data: result.image_data,
            metadata: result.metadata
          })
          
          toast.success('Image generated successfully!')
          
          // Auto-save to gallery
          if (result.image_data) {
            const timestamp = new Date().toISOString().replace(/[:.]/g, '-')
            const filename = `dreamfast-${timestamp}.png`
            
            const saveResult = await DreamFastAPI.saveImageToPublic(result.image_data, filename)
            if (saveResult.success) {
              setSavedImageUrl(saveResult.url || null)
              toast.success('Image saved to gallery!')
            } else {
              console.warn('Failed to save image to gallery:', saveResult.error)
            }
          }
          
          // Reset generation state
          setIsGenerating(false)
          setProgress(100)
          setCurrentStep('Generation completed')
          setCurrentPhase('complete')
          setTotalSteps(0)
          setCompletedSteps(0)
          setElapsedTime(0)
          setStartTime(null)
          
          return // Exit polling
        }
        
        // Check if task failed
        if (status.state === 'FAILURE') {
          const errorMsg = status.result?.error_message || 'Generation failed'
          setError(errorMsg)
          toast.error(errorMsg)
          setIsGenerating(false)
          return // Exit polling
        }
        
        // Check for timeout
        if (Date.now() - startTime > maxPollTime) {
          setError('Generation timeout - task took too long')
          toast.error('Generation timeout')
          setIsGenerating(false)
          return // Exit polling
        }
        
        // Continue polling if task is still running
        if (status.state === 'PENDING' || status.state === 'STARTED') {
          // Update queue stats during polling
          updateQueueStats()
          setTimeout(poll, pollInterval)
        }
        
      } catch (error) {
        console.error('Error polling task status:', error)
        setError('Failed to check generation status')
        toast.error('Failed to check generation status')
        setIsGenerating(false)
      }
    }
    
    // Start polling
    poll()
  }

  // Function to update queue statistics
  const updateQueueStats = async () => {
    try {
      const stats = await DreamFastAPI.getQueueStats()
      setQueueStats(stats)
    } catch (error) {
      console.error('Failed to update queue stats:', error)
    }
  }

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
        console.log('Models response:', response)
        
        // Check if response and models exist
        if (!response || !response.models) {
          console.error('Invalid models response:', response)
          toast.error('Failed to load models from server')
          return
        }
        
        // Convert models object to array
        const models = Object.values(response.models)
        console.log('Loaded models:', models.length, 'models available')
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
        toast.error(`Failed to load models: ${error instanceof Error ? error.message : 'Unknown error'}`)
      }
    }

    loadModels()
  }, [])

  // Load available LoRA models
  useEffect(() => {
    const loadLoRAModels = async () => {
      try {
        console.log('Loading LoRA models from API...')
        const response = await DreamFastAPI.getLoRAModels()
        console.log('LoRA models response:', response)
        
        if (!response.success || !response.lora_models) {
          console.error('Invalid LoRA models response:', response)
          toast.error('Failed to load LoRA models from server')
          return
        }
        
        // Convert models object to array and filter out built-in LoRA
        const allLoraModels = Object.values(response.lora_models) as LoRAModel[]
        const loraModels = allLoraModels.filter(model => model.name !== 'add-detail-xl')
        console.log('Loaded LoRA models:', loraModels.length, 'additional models available (excluding built-in add-detail-xl)')
        setAvailableLoRAModels(loraModels)
        
        if (loraModels.length === 0) {
          console.log('No additional LoRA models found (only built-in add-detail-xl is available)')
        }
      } catch (error) {
        console.error('Failed to load LoRA models:', error)
        toast.error(`Failed to load LoRA models: ${error instanceof Error ? error.message : 'Unknown error'}`)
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


  // Generate image using async task submission
  const handleGenerate = async () => {
    if (!formData.prompt.trim()) {
      toast.error('Please enter a prompt')
      return
    }

    try {
      // Save form data as preferences
      await saveFormDataAsPreferences()
      
      // Use async task submission (non-blocking)
      await generateImageAsync()
      
    } catch (error) {
      console.error('Generation failed:', error)
      setError(error instanceof Error ? error.message : 'Generation failed')
      toast.error('Generation failed')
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
    setCurrentPhase('')
    setSavedImageUrl(null)
    setTotalSteps(0)
    setCompletedSteps(0)
    setElapsedTime(0)
    setIsGenerating(false)
    setStartTime(null)
    setCurrentTaskId(null)
    setSubmittedTasks([])
    setShowSubmissionFeedback(false)
    
    // Clear any existing progress interval
    if (progressInterval) {
      clearInterval(progressInterval)
      setProgressInterval(null)
    }
  }

  // Timer for elapsed time during generation
  useEffect(() => {
    let timer: number | null = null
    
    if (isGenerating && startTime) {
      timer = setInterval(() => {
        const now = Date.now()
        const elapsed = Math.floor((now - startTime) / 1000)
        setElapsedTime(elapsed)
      }, 100) // Update every 100ms for smooth counting
    }
    
    return () => {
      if (timer) {
        clearInterval(timer)
      }
    }
  }, [isGenerating, startTime])

  // Cleanup interval on unmount
  useEffect(() => {
    return () => {
      if (progressInterval) {
        clearInterval(progressInterval)
      }
    }
  }, [progressInterval])

  // Load initial queue stats
  useEffect(() => {
    updateQueueStats()
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-6xl mx-auto px-4">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Generate Images</h1>
          <p className="text-gray-600">Create stunning AI artwork with DreamFast</p>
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

                <div>
                  <label className="label">Scheduler</label>
                  <select
                    value={formData.scheduler}
                    onChange={(e) => handleFormChange('scheduler', e.target.value)}
                    className="input"
                  >
                    <option value="DPM++ 2M">DPM++ 2M (Recommended)</option>
                    <option value="Euler a">Euler a (Fast)</option>
                    <option value="Euler">Euler (Stable)</option>
                    <option value="DDIM">DDIM (Classic)</option>
                    <option value="LMS">LMS (Alternative)</option>
                  </select>
                  <p className="text-xs text-gray-500 mt-1">
                    DPM++ 2M is recommended for best quality. Euler a is faster but may be less stable.
                  </p>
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
                  disabled={!formData.prompt.trim()}
                  className={`w-full text-lg py-3 ${
                    isGenerating 
                      ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white' 
                      : 'btn-primary'
                  }`}
                >
                  {isGenerating ? (
                    <>
                      <Palette className="h-5 w-5 mr-2 animate-pulse" />
                      {submittedTasks.length > 1 ? 'Add to Queue' : 'Task Submitted'}
                    </>
                  ) : (
                    <>
                      <Sparkles className="h-5 w-5 mr-2" />
                      Generate Image
                    </>
                  )}
                </button>
                {isGenerating && showSubmissionFeedback && (
                  <div className="text-center text-sm text-gray-600 mt-2 animate-pulse">
                    {submittedTasks.length > 1 
                      ? 'Your task has been queued! You can submit more tasks while waiting.' 
                      : 'Task submitted successfully! Processing in background...'
                    }
                  </div>
                )}
              </div>
            </div>

            {/* Queue Status Section */}
            {(queueStats || currentTaskId) && (
              <div className="card border-2 border-blue-200 shadow-lg">
                <div className="card-header">
                  <h3 className="text-lg font-semibold text-gray-900 flex items-center">
                    <Activity className="h-5 w-5 mr-2" />
                    Task Queue Status
                  </h3>
                </div>
                <div className="card-body">
                  {submittedTasks.length > 0 && (
                    <div className="mb-4 p-3 bg-blue-50 rounded-lg">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium text-blue-800">
                          Submitted Tasks:
                        </span>
                        <span className="text-xs font-mono text-blue-600">
                          {submittedTasks.length} total
                        </span>
                      </div>
                      <div className="mt-2 space-y-1">
                        {submittedTasks.slice(-3).map((taskId) => (
                          <div key={taskId} className="flex items-center justify-between text-xs">
                            <span className="font-mono text-blue-600">
                              {taskId.substring(0, 8)}...
                            </span>
                            <span className={`px-2 py-1 rounded text-xs ${
                              taskId === currentTaskId 
                                ? 'bg-green-100 text-green-800' 
                                : 'bg-gray-100 text-gray-600'
                            }`}>
                              {taskId === currentTaskId ? 'Active' : 'Queued'}
                            </span>
                          </div>
                        ))}
                        {submittedTasks.length > 3 && (
                          <div className="text-xs text-blue-600 text-center">
                            ... and {submittedTasks.length - 3} more
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                  
                  {queueStats && (
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div className="text-center p-2 bg-green-50 rounded">
                        <div className="font-semibold text-green-800">
                          {queueStats.active_tasks}
                        </div>
                        <div className="text-green-600">Active</div>
                      </div>
                      <div className="text-center p-2 bg-yellow-50 rounded">
                        <div className="font-semibold text-yellow-800">
                          {queueStats.pending_tasks}
                        </div>
                        <div className="text-yellow-600">Pending</div>
                      </div>
                    </div>
                  )}
                  
                  {queueStats && queueStats.total_queued > 0 && (
                    <div className="mt-3 text-xs text-gray-600 text-center">
                      Tasks are processed sequentially - your task will start when ready
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Enhanced Progress with Friendly Experience - Only show when actually processing */}
            {(isGenerating && (currentPhase === 'initializing' || currentPhase === 'processing' || currentPhase === 'finalizing' || currentPhase === 'complete' || currentPhase === 'error')) && (
              <div className="card border-2 border-gradient-to-r from-purple-200 to-pink-200 shadow-lg">
                <div className="card-body">
                  <div className="space-y-8">
                    {/* Main Status with Friendly Message */}
                    <div className="text-center space-y-4">
                      <div className="flex items-center justify-center">
                        <div className={`p-4 rounded-full ${
                          currentPhase === 'initializing' ? 'bg-blue-100' :
                          currentPhase === 'processing' ? 'bg-purple-100' :
                          currentPhase === 'finalizing' ? 'bg-yellow-100' :
                          currentPhase === 'complete' ? 'bg-green-100' :
                          'bg-red-100'
                        }`}>
                          {currentPhase === 'initializing' && <Brain className="h-10 w-10 animate-pulse text-blue-600" />}
                          {currentPhase === 'processing' && <Palette className="h-10 w-10 animate-bounce text-purple-600" />}
                          {currentPhase === 'finalizing' && <Zap className="h-10 w-10 animate-pulse text-yellow-600" />}
                          {currentPhase === 'complete' && <CheckCircle className="h-10 w-10 text-green-600 animate-bounce" />}
                          {currentPhase === 'error' && <AlertCircle className="h-10 w-10 text-red-600" />}
                        </div>
                      </div>
                      <div className="space-y-2">
                        <h3 className="text-xl font-bold text-gray-800">
                          {currentPhase === 'initializing' && '🧠 Preparing Magic'}
                          {currentPhase === 'processing' && '🎨 Creating Art'}
                          {currentPhase === 'finalizing' && '✨ Adding Polish'}
                          {currentPhase === 'complete' && '🎉 Complete!'}
                          {currentPhase === 'error' && '😅 Oops!'}
                        </h3>
                        <p className="text-base text-gray-600 leading-relaxed max-w-md mx-auto">
                          {currentStep}
                        </p>
                      </div>
                    </div>

                    {/* User Prompt Display */}
                    <div className="bg-gradient-to-r from-indigo-50 to-blue-50 rounded-2xl p-6 shadow-md border border-indigo-100">
                      <div className="text-center space-y-3">
                        <div className="flex items-center justify-center space-x-2 text-indigo-700 mb-2">
                          <Sparkles className="h-5 w-5" />
                          <span className="text-base font-semibold">Your Prompt</span>
                        </div>
                        <div className="bg-white rounded-xl p-4 shadow-sm border border-indigo-100">
                          <p className="text-gray-800 font-medium leading-relaxed">
                            {formData.prompt}
                          </p>
                        </div>
                        {formData.negative_prompt && (
                          <div className="text-center">
                            <div className="text-xs text-gray-500 mb-1">Negative Prompt</div>
                            <div className="bg-gray-50 rounded-lg p-3 text-sm text-gray-600 italic">
                              {formData.negative_prompt}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Enhanced Progress Bar */}
                    <div className="space-y-6">
                      <div className="relative">
                        <div className="h-4 rounded-full overflow-hidden bg-gradient-to-r from-gray-100 to-gray-200 shadow-inner">
                          <div 
                            className="h-full bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500 transition-all duration-1000 ease-out relative shadow-lg"
                            style={{ width: `${progress}%` }}
                          >
                            <div className="absolute inset-0 bg-white opacity-20 animate-pulse"></div>
                            <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white to-transparent opacity-30 animate-pulse"></div>
                          </div>
                        </div>
                      </div>
                      
                      {/* Centered Time Counter */}
                      <div className="flex justify-center">
                        <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl p-6 shadow-md border border-blue-100">
                          <div className="text-center space-y-2">
                            <div className="flex items-center justify-center space-x-2 text-blue-700 mb-2">
                              <Clock className="h-5 w-5" />
                              <span className="text-sm font-semibold">Elapsed Time</span>
                            </div>
                            <div className="text-3xl font-bold text-blue-800 font-mono">
                              {formatTimeRemaining(elapsedTime)}
                            </div>
                            <div className="text-sm text-blue-600 font-medium">
                              {currentPhase === 'processing' ? 'Creating your artwork...' : 'Working hard...'}
                            </div>
                          </div>
                        </div>
                      </div>
                      
                      {/* Step Information (when processing) */}
                      {currentPhase === 'processing' && (
                        <div className="flex justify-center">
                          <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-2xl p-6 shadow-md border border-purple-100">
                            <div className="text-center space-y-2">
                              <div className="flex items-center justify-center space-x-2 text-purple-700 mb-2">
                                <Palette className="h-5 w-5" />
                                <span className="text-sm font-semibold">Inference Steps</span>
                              </div>
                              <div className="text-2xl font-bold text-purple-800 font-mono">
                                {completedSteps} / {totalSteps}
                              </div>
                              <div className="text-sm text-purple-600 font-medium">
                                {completedSteps > 0 ? 'Painting in progress...' : 'Starting to paint...'}
                              </div>
                            </div>
                          </div>
                        </div>
                      )}
                    </div>

                    {/* Enhanced Phase Journey */}
                    <div className="space-y-4">
                      <h4 className="text-base font-semibold text-gray-700 text-center">Creation Journey</h4>
                      <div className="flex items-center justify-between px-4">
                        {[
                          { id: 'initializing', name: 'Setup', icon: Brain, emoji: '🧠', color: 'blue' },
                          { id: 'processing', name: 'Paint', icon: Palette, emoji: '🎨', color: 'purple' },
                          { id: 'finalizing', name: 'Polish', icon: Zap, emoji: '✨', color: 'yellow' }
                        ].map((phase, index) => {
                          const isActive = currentPhase === phase.id
                          const isCompleted = ['initializing', 'processing', 'finalizing'].indexOf(currentPhase) > index
                          
                          return (
                            <div key={phase.id} className="flex flex-col items-center space-y-3 flex-1 relative">
                              <div className={`w-14 h-14 rounded-full flex items-center justify-center text-xl shadow-lg transition-all duration-300 ${
                                isActive
                                  ? `bg-gradient-to-r from-${phase.color}-500 to-${phase.color}-600 text-white animate-pulse shadow-${phase.color}-200`
                                  : isCompleted
                                  ? 'bg-gradient-to-r from-green-500 to-green-600 text-white shadow-green-200'
                                  : 'bg-gray-200 text-gray-400 shadow-gray-100'
                              }`}>
                                {isCompleted ? '✓' : phase.emoji}
                              </div>
                              <div className={`text-sm font-semibold text-center px-2 py-1 rounded-lg ${
                                isActive 
                                  ? `bg-${phase.color}-100 text-${phase.color}-800` 
                                  : isCompleted 
                                  ? 'bg-green-100 text-green-800' 
                                  : 'bg-gray-100 text-gray-500'
                              }`}>
                                {phase.name}
                              </div>
                              {index < 2 && (
                                <div className={`absolute top-7 left-1/2 w-full h-1 rounded-full transform translate-x-1/2 ${
                                  isCompleted ? 'bg-gradient-to-r from-green-500 to-green-400' : 'bg-gray-200'
                                }`}></div>
                              )}
                            </div>
                          )
                        })}
                      </div>
                    </div>

                    {/* Enhanced Model and Settings Info */}
                    {selectedModel && (
                      <div className="bg-gradient-to-r from-gray-50 to-gray-100 rounded-2xl p-6 shadow-md border border-gray-200">
                        <div className="text-center space-y-4">
                          <div className="text-base font-semibold text-gray-700 mb-4">Current Settings</div>
                          <div className="grid grid-cols-2 gap-3 text-sm">
                            <div className="bg-white rounded-xl px-4 py-3 shadow-sm border border-gray-100">
                              <div className="font-semibold text-gray-600 text-xs uppercase tracking-wide mb-1">Model</div>
                              <div className="font-bold text-gray-800 truncate">{selectedModel.name}</div>
                            </div>
                            <div className="bg-white rounded-xl px-4 py-3 shadow-sm border border-gray-100">
                              <div className="font-semibold text-gray-600 text-xs uppercase tracking-wide mb-1">Steps</div>
                              <div className="font-bold text-gray-800">{formData.num_inference_steps}</div>
                            </div>
                            <div className="bg-white rounded-xl px-4 py-3 shadow-sm border border-gray-100">
                              <div className="font-semibold text-gray-600 text-xs uppercase tracking-wide mb-1">Size</div>
                              <div className="font-bold text-gray-800">{formData.width}×{formData.height}</div>
                            </div>
                            <div className="bg-white rounded-xl px-4 py-3 shadow-sm border border-gray-100">
                              <div className="font-semibold text-gray-600 text-xs uppercase tracking-wide mb-1">CFG Scale</div>
                              <div className="font-bold text-gray-800">{formData.guidance_scale}</div>
                            </div>
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Enhanced Motivational Message */}
                    {currentPhase === 'processing' && (
                      <div className="text-center">
                        <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-2xl p-4 border border-purple-100">
                          <div className="text-base text-purple-700 italic font-medium">
                            "Every great artwork starts with a single brushstroke..." 🖌️
                          </div>
                        </div>
                      </div>
                    )}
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
