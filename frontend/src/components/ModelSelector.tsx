import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Check, Zap, Settings, Palette, ChevronDown, X, Heart } from 'lucide-react'
import { ModelInfo } from '../types/api'

interface ModelSelectorProps {
  models: ModelInfo[]
  selectedModel: ModelInfo | null
  onModelSelect: (model: ModelInfo) => void
  onToggleFavorite?: (model: ModelInfo) => void
  compact?: boolean
}

export default function ModelSelector({ models, selectedModel, onModelSelect, onToggleFavorite, compact = false }: ModelSelectorProps) {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [activeTab, setActiveTab] = useState<string>('all')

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

  const handleModelSelect = (model: ModelInfo) => {
    onModelSelect(model)
    setIsModalOpen(false)
  }

  // Group models by architecture
  const groupedModels = models.reduce((acc, model) => {
    if (!acc[model.architecture]) {
      acc[model.architecture] = []
    }
    acc[model.architecture].push(model)
    return acc
  }, {} as Record<string, ModelInfo[]>)

  // Get available architectures
  const architectures = Object.keys(groupedModels).sort()

  // Get models for current tab
  const getModelsForTab = () => {
    if (activeTab === 'all') {
      return models
    }
    if (activeTab === 'favorites') {
      return models.filter(model => model.is_favorite)
    }
    return groupedModels[activeTab] || []
  }

  // Get favorite models count
  const favoriteModelsCount = models.filter(model => model.is_favorite).length

  // Set initial tab when modal opens
  const handleModalOpen = () => {
    setIsModalOpen(true)
    // Set tab to the architecture of the currently selected model, or 'all' if none selected
    if (selectedModel) {
      setActiveTab(selectedModel.architecture)
    } else {
      setActiveTab('all')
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
      <div>
        {/* Model Card Button */}
        <button
          onClick={handleModalOpen}
          className="w-full p-4 border border-gray-300 rounded-lg hover:border-primary-400 hover:bg-gray-50 transition-colors text-left"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              {selectedModel ? (
                <>
                  {getArchitectureIcon(selectedModel.architecture)}
                  <div>
                    <div className="font-medium text-gray-900">{selectedModel.name}</div>
                    <div className="text-sm text-gray-600">
                      {getArchitectureLabel(selectedModel.architecture)} • {selectedModel.size_gb.toFixed(1)} GB
                    </div>
                  </div>
                </>
              ) : (
                <>
                  <Settings className="h-5 w-5 text-gray-400" />
                  <div className="text-gray-500">Select a model...</div>
                </>
              )}
            </div>
            <ChevronDown className="h-4 w-4 text-gray-400" />
          </div>
        </button>

        {/* Modal */}
        <AnimatePresence>
          {isModalOpen && (
            <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
              {/* Backdrop */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="absolute inset-0 bg-black/50"
                onClick={() => setIsModalOpen(false)}
              />
              
              {/* Modal Content */}
              <motion.div
                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                animate={{ opacity: 1, scale: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95, y: 20 }}
                className="relative bg-white rounded-xl shadow-xl max-w-4xl w-full max-h-[80vh] overflow-hidden"
              >
                {/* Header */}
                <div className="flex items-center justify-between p-6 border-b border-gray-200">
                  <h2 className="text-xl font-semibold text-gray-900">Select Model</h2>
                  <button
                    onClick={() => setIsModalOpen(false)}
                    className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    <X className="h-5 w-5 text-gray-500" />
                  </button>
                </div>

                {/* Tabs */}
                <div className="border-b border-gray-200">
                  <nav className="flex px-6">
                    <button
                      onClick={() => setActiveTab('all')}
                      className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                        activeTab === 'all'
                          ? 'border-primary-500 text-primary-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      }`}
                    >
                      All Models ({models.length})
                    </button>
                    {favoriteModelsCount > 0 && (
                      <button
                        onClick={() => setActiveTab('favorites')}
                        className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors flex items-center space-x-2 ${
                          activeTab === 'favorites'
                            ? 'border-primary-500 text-primary-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                        }`}
                      >
                        <Heart className="h-4 w-4" />
                        <span>Favorites ({favoriteModelsCount})</span>
                      </button>
                    )}
                    {architectures.map((arch) => (
                      <button
                        key={arch}
                        onClick={() => setActiveTab(arch)}
                        className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors flex items-center space-x-2 ${
                          activeTab === arch
                            ? 'border-primary-500 text-primary-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                        }`}
                      >
                        {getArchitectureIcon(arch)}
                        <span>{getArchitectureLabel(arch)} ({groupedModels[arch].length})</span>
                      </button>
                    ))}
                  </nav>
                </div>

                {/* Content */}
                <div className="p-6 overflow-y-auto max-h-[calc(80vh-180px)]">
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {getModelsForTab().map((model) => {
                      const isSelected = selectedModel?.name === model.name
                      
                      return (
                        <motion.div
                          key={model.name}
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          whileHover={{ scale: 1.02 }}
                          whileTap={{ scale: 0.98 }}
                          className={`model-card cursor-pointer ${isSelected ? 'selected' : ''}`}
                          onClick={() => handleModelSelect(model)}
                        >
                          <div className="card-body">
                            <div className="flex items-start justify-between mb-3">
                              <div className="flex items-center space-x-2">
                                {getArchitectureIcon(model.architecture)}
                                <span className={`badge ${getArchitectureColor(model.architecture)}`}>
                                  {getArchitectureLabel(model.architecture)}
                                </span>
                              </div>
                              <div className="flex items-center space-x-2">
                                {onToggleFavorite && (
                                  <button
                                    onClick={(e) => {
                                      e.stopPropagation()
                                      onToggleFavorite(model)
                                    }}
                                    className={`p-1 rounded transition-colors ${
                                      model.is_favorite
                                        ? 'text-red-500 hover:text-red-600'
                                        : 'text-gray-400 hover:text-red-500'
                                    }`}
                                    title={model.is_favorite ? 'Remove from favorites' : 'Add to favorites'}
                                  >
                                    <Heart className={`h-4 w-4 ${model.is_favorite ? 'fill-current' : ''}`} />
                                  </button>
                                )}
                                {isSelected && (
                                  <Check className="h-5 w-5 text-primary-600" />
                                )}
                              </div>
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
                  
                  {/* Empty state */}
                  {getModelsForTab().length === 0 && (
                    <div className="text-center py-12">
                      <Settings className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-lg font-medium text-gray-900 mb-2">No Models Found</h3>
                      <p className="text-gray-600">
                        {activeTab === 'all' 
                          ? 'No models are available.' 
                          : `No ${getArchitectureLabel(activeTab)} models found.`
                        }
                      </p>
                    </div>
                  )}
                </div>
              </motion.div>
            </div>
          )}
        </AnimatePresence>
      </div>
    )
  }

  // Full grid layout for non-compact mode (existing behavior)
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
