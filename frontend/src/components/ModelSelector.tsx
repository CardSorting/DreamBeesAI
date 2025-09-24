import { motion } from 'framer-motion'
import { Check, Zap, Settings, Palette } from 'lucide-react'
import { ModelInfo } from '../types/api'

interface ModelSelectorProps {
  models: ModelInfo[]
  selectedModel: ModelInfo | null
  onModelSelect: (model: ModelInfo) => void
  compact?: boolean
}

export default function ModelSelector({ models, selectedModel, onModelSelect, compact = false }: ModelSelectorProps) {
  const getArchitectureIcon = (architecture: string) => {
    switch (architecture) {
      case 'sd15':
        return <Palette className="h-4 w-4" />
      case 'sdxl':
        return <Zap className="h-4 w-4" />
      case 'vpred':
        return <Settings className="h-4 w-4" />
      default:
        return <Settings className="h-4 w-4" />
    }
  }

  const getArchitectureColor = (architecture: string) => {
    switch (architecture) {
      case 'sd15':
        return 'bg-blue-100 text-blue-800'
      case 'sdxl':
        return 'bg-purple-100 text-purple-800'
      case 'vpred':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getArchitectureLabel = (architecture: string) => {
    switch (architecture) {
      case 'sd15':
        return 'SD 1.5'
      case 'sdxl':
        return 'SDXL'
      case 'vpred':
        return 'V-pred'
      default:
        return architecture.toUpperCase()
    }
  }

  if (models.length === 0) {
    return (
      <div className="text-center py-8">
        <Settings className="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-gray-900 mb-2">No Models Available</h3>
        <p className="text-gray-600">Please check your model directory and restart the server.</p>
      </div>
    )
  }

  if (compact) {
    return (
      <select
        value={selectedModel?.name || ''}
        onChange={(e) => {
          const model = models.find(m => m.name === e.target.value)
          if (model) onModelSelect(model)
        }}
        className="input"
      >
        <option value="">Select a model...</option>
        {models.map((model) => (
          <option key={model.name} value={model.name}>
            {model.name} ({getArchitectureLabel(model.architecture)})
          </option>
        ))}
      </select>
    )
  }

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {models.map((model) => {
          const isSelected = selectedModel?.name === model.name
          
          return (
            <motion.div
              key={model.name}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              className={`model-card ${isSelected ? 'selected' : ''}`}
              onClick={() => onModelSelect(model)}
            >
              <div className="card-body">
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center space-x-2">
                    {getArchitectureIcon(model.architecture)}
                    <span className={`badge ${getArchitectureColor(model.architecture)}`}>
                      {getArchitectureLabel(model.architecture)}
                    </span>
                  </div>
                  {isSelected && (
                    <Check className="h-5 w-5 text-primary-600" />
                  )}
                </div>

                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {model.name}
                </h3>

                <div className="space-y-2 text-sm text-gray-600">
                  <div className="flex justify-between">
                    <span>Size:</span>
                    <span className="font-medium">{model.size_gb.toFixed(1)} GB</span>
                  </div>
                  
                  <div className="flex justify-between">
                    <span>CFG:</span>
                    <span className="font-medium">
                      {model.recommended_cfg.default}
                    </span>
                  </div>
                  
                  <div className="flex justify-between">
                    <span>Steps:</span>
                    <span className="font-medium">
                      {model.recommended_steps.default}
                    </span>
                  </div>
                </div>

                {model.is_fallback && (
                  <div className="mt-3">
                    <span className="badge badge-warning">
                      Recommended
                    </span>
                  </div>
                )}

                {/* V-pred specific info */}
                {model.architecture === 'vpred' && model.default_prompts && (
                  <div className="mt-3 p-2 bg-green-50 rounded-lg">
                    <p className="text-xs text-green-800 font-medium mb-1">V-prediction Model</p>
                    <p className="text-xs text-green-700">
                      Includes default prompts for optimal results
                    </p>
                  </div>
                )}

                {/* SDXL specific info */}
                {model.architecture === 'sdxl' && (
                  <div className="mt-3 p-2 bg-purple-50 rounded-lg">
                    <p className="text-xs text-purple-800 font-medium mb-1">SDXL Model</p>
                    <p className="text-xs text-purple-700">
                      Supports LoRA adapters for enhanced detail
                    </p>
                  </div>
                )}
              </div>
            </motion.div>
          )
        })}
      </div>

      {/* Selected Model Details */}
      {selectedModel && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="card bg-primary-50 border-primary-200"
        >
          <div className="card-body">
            <h3 className="text-lg font-semibold text-primary-900 mb-3">
              Selected Model: {selectedModel.name}
            </h3>
            
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-primary-700">Architecture:</span>
                <span className="ml-2 font-medium text-primary-900">
                  {getArchitectureLabel(selectedModel.architecture)}
                </span>
              </div>
              <div>
                <span className="text-primary-700">Size:</span>
                <span className="ml-2 font-medium text-primary-900">
                  {selectedModel.size_gb.toFixed(1)} GB
                </span>
              </div>
            </div>

            <div className="mt-4">
              <h4 className="text-sm font-medium text-primary-800 mb-2">Recommended Settings</h4>
              <div className="grid grid-cols-3 gap-4 text-sm">
                <div>
                  <span className="text-primary-700">CFG Scale:</span>
                  <span className="ml-1 font-medium text-primary-900">
                    {selectedModel.recommended_cfg.default}
                  </span>
                </div>
                <div>
                  <span className="text-primary-700">Steps:</span>
                  <span className="ml-1 font-medium text-primary-900">
                    {selectedModel.recommended_steps.default}
                  </span>
                </div>
                <div>
                  <span className="text-primary-700">Schedulers:</span>
                  <span className="ml-1 font-medium text-primary-900">
                    {selectedModel.recommended_samplers.slice(0, 2).join(', ')}
                  </span>
                </div>
              </div>
            </div>

            <div className="mt-4">
              <h4 className="text-sm font-medium text-primary-800 mb-2">Recommended Resolutions</h4>
              <div className="flex flex-wrap gap-2">
                {selectedModel.recommended_resolutions.slice(0, 6).map((res) => (
                  <span
                    key={res.label}
                    className="badge badge-secondary"
                  >
                    {res.label}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  )
}
