import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { RefreshCw, Download, Info, Loader2, CheckCircle, XCircle } from 'lucide-react'
import toast from 'react-hot-toast'
import { DreamFastAPI } from '../services/api'
import { ModelInfo, ModelsResponse } from '../types/api'
import ModelSelector from '../components/ModelSelector'

export default function ModelsPage() {
  const [models, setModels] = useState<ModelInfo[]>([])
  const [selectedModel, setSelectedModel] = useState<ModelInfo | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isLoadingModel, setIsLoadingModel] = useState(false)
  const [isSwitchingModel, setIsSwitchingModel] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Load models on component mount
  useEffect(() => {
    loadModels()
  }, [])

  const loadModels = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const response = await DreamFastAPI.getModels()
      const modelList = Object.values(response.models)
      setModels(modelList)
      
      // Try to get current model info
      try {
        const status = await DreamFastAPI.getStatus()
        if (status.current_model) {
          const currentModel = modelList.find(m => m.name === status.current_model)
          if (currentModel) {
            setSelectedModel(currentModel)
          }
        }
      } catch (e) {
        console.warn('Could not get current model status:', e)
      }
    } catch (error) {
      console.error('Failed to load models:', error)
      setError(error instanceof Error ? error.message : 'Failed to load models')
      toast.error('Failed to load models')
    } finally {
      setIsLoading(false)
    }
  }

  const handleModelSelect = (model: ModelInfo) => {
    setSelectedModel(model)
  }

  const handleSwitchModel = async () => {
    if (!selectedModel) {
      toast.error('Please select a model first')
      return
    }

    try {
      setIsSwitchingModel(true)
      const result = await DreamFastAPI.switchModel({ model_name: selectedModel.name })
      
      if (result.success) {
        toast.success(`Switched to ${selectedModel.name}`)
      } else {
        toast.error('Failed to switch model')
      }
    } catch (error) {
      console.error('Failed to switch model:', error)
      toast.error(error instanceof Error ? error.message : 'Failed to switch model')
    } finally {
      setIsSwitchingModel(false)
    }
  }

  const handleLoadModel = async () => {
    if (!selectedModel) {
      toast.error('Please select a model first')
      return
    }

    try {
      setIsLoadingModel(true)
      const result = await DreamFastAPI.loadModel(selectedModel.name)
      
      if (result.success) {
        toast.success(`Model ${selectedModel.name} loaded successfully`)
      } else {
        toast.error('Failed to load model')
      }
    } catch (error) {
      console.error('Failed to load model:', error)
      toast.error(error instanceof Error ? error.message : 'Failed to load model')
    } finally {
      setIsLoadingModel(false)
    }
  }

  const getArchitectureStats = () => {
    const stats = models.reduce((acc, model) => {
      acc[model.architecture] = (acc[model.architecture] || 0) + 1
      return acc
    }, {} as Record<string, number>)
    return stats
  }

  const getTotalSize = () => {
    return models.reduce((total, model) => total + model.size_gb, 0)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin text-primary-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Loading Models</h3>
          <p className="text-gray-600">Discovering available models...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <XCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">Failed to Load Models</h3>
        <p className="text-gray-600 mb-4">{error}</p>
        <button onClick={loadModels} className="btn-primary">
          <RefreshCw className="h-4 w-4 mr-2" />
          Retry
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Model Management</h1>
          <p className="text-gray-600">Manage and switch between different AI models</p>
        </div>
        <button onClick={loadModels} className="btn-outline">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">{models.length}</div>
            <div className="text-sm text-gray-600">Total Models</div>
          </div>
        </div>
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">{getTotalSize().toFixed(1)} GB</div>
            <div className="text-sm text-gray-600">Total Size</div>
          </div>
        </div>
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">{Object.keys(getArchitectureStats()).length}</div>
            <div className="text-sm text-gray-600">Architectures</div>
          </div>
        </div>
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">
              {selectedModel ? (
                <CheckCircle className="h-6 w-6 text-green-500 mx-auto" />
              ) : (
                <XCircle className="h-6 w-6 text-gray-400 mx-auto" />
              )}
            </div>
            <div className="text-sm text-gray-600">Selected</div>
          </div>
        </div>
      </div>

      {/* Architecture Breakdown */}
      <div className="card">
        <div className="card-header">
          <h2 className="text-lg font-semibold text-gray-900">Architecture Breakdown</h2>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {Object.entries(getArchitectureStats()).map(([arch, count]) => (
              <div key={arch} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <span className="font-medium text-gray-900">{arch.toUpperCase()}</span>
                <span className="badge badge-primary">{count} models</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Model Selection */}
      <div className="card">
        <div className="card-header">
          <h2 className="text-lg font-semibold text-gray-900">Select Model</h2>
        </div>
        <div className="card-body">
          <ModelSelector
            models={models}
            selectedModel={selectedModel}
            onModelSelect={handleModelSelect}
          />
        </div>
      </div>

      {/* Model Actions */}
      {selectedModel && (
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900">Model Actions</h2>
          </div>
          <div className="card-body">
            <div className="flex flex-col sm:flex-row gap-4">
              <button
                onClick={handleSwitchModel}
                disabled={isSwitchingModel}
                className="btn-primary flex-1"
              >
                {isSwitchingModel ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Switching...
                  </>
                ) : (
                  <>
                    <RefreshCw className="h-4 w-4 mr-2" />
                    Switch Model
                  </>
                )}
              </button>
              <button
                onClick={handleLoadModel}
                disabled={isLoadingModel}
                className="btn-outline flex-1"
              >
                {isLoadingModel ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Loading...
                  </>
                ) : (
                  <>
                    <Download className="h-4 w-4 mr-2" />
                    Load Model
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Model Information */}
      {selectedModel && (
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900">Model Information</h2>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="font-medium text-gray-900 mb-3">Basic Information</h3>
                <dl className="space-y-2">
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">Name:</dt>
                    <dd className="text-sm font-medium text-gray-900">{selectedModel.name}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">Architecture:</dt>
                    <dd className="text-sm font-medium text-gray-900">{selectedModel.architecture}</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">Size:</dt>
                    <dd className="text-sm font-medium text-gray-900">{selectedModel.size_gb.toFixed(1)} GB</dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">Path:</dt>
                    <dd className="text-sm font-medium text-gray-900 font-mono">{selectedModel.path}</dd>
                  </div>
                </dl>
              </div>
              
              <div>
                <h3 className="font-medium text-gray-900 mb-3">Recommended Settings</h3>
                <dl className="space-y-2">
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">CFG Scale:</dt>
                    <dd className="text-sm font-medium text-gray-900">
                      {selectedModel.recommended_cfg.default} (range: {selectedModel.recommended_cfg.min}-{selectedModel.recommended_cfg.max})
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">Steps:</dt>
                    <dd className="text-sm font-medium text-gray-900">
                      {selectedModel.recommended_steps.default} (range: {selectedModel.recommended_steps.min}-{selectedModel.recommended_steps.max})
                    </dd>
                  </div>
                  <div className="flex justify-between">
                    <dt className="text-sm text-gray-600">Schedulers:</dt>
                    <dd className="text-sm font-medium text-gray-900">
                      {selectedModel.recommended_samplers.join(', ')}
                    </dd>
                  </div>
                </dl>
              </div>
            </div>

            {/* V-pred specific info */}
            {selectedModel.architecture === 'vpred' && selectedModel.default_prompts && (
              <div className="mt-6 pt-6 border-t">
                <h3 className="font-medium text-gray-900 mb-3">V-prediction Default Prompts</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm font-medium text-gray-700">Positive Prompt:</label>
                    <p className="text-sm text-gray-600 mt-1 p-2 bg-gray-50 rounded">
                      {selectedModel.default_prompts.positive}
                    </p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-700">Negative Prompt:</label>
                    <p className="text-sm text-gray-600 mt-1 p-2 bg-gray-50 rounded">
                      {selectedModel.default_prompts.negative}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
