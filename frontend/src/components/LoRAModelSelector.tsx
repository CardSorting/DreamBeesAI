import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Check, X, Zap, Sparkles, Heart } from 'lucide-react'
import { LoRAModel } from '../types/api'

interface LoRAModelSelectorProps {
  loraModels: LoRAModel[]
  selectedLoRA: LoRAModel | null
  onLoRASelect: (lora: LoRAModel | null) => void
  onToggleFavorite?: (lora: LoRAModel) => void
  builtInLoRAName?: string
}

export default function LoRAModelSelector({ 
  loraModels, 
  selectedLoRA, 
  onLoRASelect, 
  onToggleFavorite,
  builtInLoRAName = 'add-detail-xl' 
}: LoRAModelSelectorProps) {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [activeTab, setActiveTab] = useState<string>('all')

  const handleLoRASelect = (lora: LoRAModel | null) => {
    onLoRASelect(lora)
    setIsModalOpen(false)
  }

  const handleModalOpen = () => {
    setIsModalOpen(true)
  }

  // Filter out built-in LoRA from available options
  const availableLoRAModels = loraModels.filter(lora => lora.name !== builtInLoRAName)

  // Get LoRA models for current tab
  const getLoRAModelsForTab = () => {
    if (activeTab === 'all') {
      return availableLoRAModels
    }
    if (activeTab === 'favorites') {
      return availableLoRAModels.filter(lora => lora.is_favorite)
    }
    return availableLoRAModels
  }

  // Get favorite LoRA models count
  const favoriteLoRACount = availableLoRAModels.filter(lora => lora.is_favorite).length

  if (availableLoRAModels.length === 0) {
    return (
      <div className="text-center py-4">
        <Sparkles className="h-8 w-8 text-gray-400 mx-auto mb-2" />
        <p className="text-sm text-gray-600">No additional LoRA models available</p>
        <p className="text-xs text-gray-500 mt-1">Built-in add-detail-xl LoRA is already active</p>
      </div>
    )
  }

  return (
    <div>
      {/* LoRA Model Card Button */}
      <button
        onClick={handleModalOpen}
        className="w-full p-4 border border-gray-300 rounded-lg hover:border-primary-400 hover:bg-gray-50 transition-colors text-left"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {selectedLoRA ? (
              <>
                <Zap className="h-5 w-5 text-purple-500" />
                <div>
                  <div className="font-medium text-gray-900">{selectedLoRA.name}</div>
                  <div className="text-sm text-gray-600">{selectedLoRA.description}</div>
                </div>
              </>
            ) : (
              <>
                <Sparkles className="h-5 w-5 text-gray-400" />
                <div className="text-gray-500">Select additional LoRA...</div>
              </>
            )}
          </div>
          <div className="flex items-center space-x-2">
            {selectedLoRA && (
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  handleLoRASelect(null)
                }}
                className="p-1 hover:bg-gray-200 rounded transition-colors"
                title="Remove LoRA"
              >
                <X className="h-4 w-4 text-gray-500" />
              </button>
            )}
            <div className="text-xs text-gray-400">
              {availableLoRAModels.length} available
            </div>
          </div>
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
              <div className="p-6 border-b border-gray-200">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-xl font-semibold text-gray-900">Select Additional LoRA Model</h2>
                    <p className="text-sm text-gray-600 mt-1">Built-in add-detail-xl LoRA is always active</p>
                  </div>
                  <button
                    onClick={() => setIsModalOpen(false)}
                    className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    <X className="h-5 w-5 text-gray-500" />
                  </button>
                </div>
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
                    All LoRA Models ({availableLoRAModels.length})
                  </button>
                  {favoriteLoRACount > 0 && (
                    <button
                      onClick={() => setActiveTab('favorites')}
                      className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors flex items-center space-x-2 ${
                        activeTab === 'favorites'
                          ? 'border-primary-500 text-primary-600'
                          : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      }`}
                    >
                      <Heart className="h-4 w-4" />
                      <span>Favorites ({favoriteLoRACount})</span>
                    </button>
                  )}
                </nav>
              </div>

              {/* Content */}
              <div className="p-6 overflow-y-auto max-h-[calc(80vh-120px)]">
                {/* None Option */}
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`mb-4 p-4 border-2 rounded-lg cursor-pointer transition-colors ${
                    !selectedLoRA
                      ? 'border-primary-500 bg-primary-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                  onClick={() => handleLoRASelect(null)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      <Sparkles className="h-5 w-5 text-gray-400" />
                      <div>
                        <div className="font-medium text-gray-900">None</div>
                        <div className="text-sm text-gray-600">Use built-in add-detail-xl LoRA only</div>
                      </div>
                    </div>
                    {!selectedLoRA && (
                      <Check className="h-5 w-5 text-primary-600" />
                    )}
                  </div>
                </motion.div>

                {/* LoRA Models Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {getLoRAModelsForTab().map((lora) => {
                    const isSelected = selectedLoRA?.name === lora.name
                    
                    return (
                      <motion.div
                        key={lora.name}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        className={`model-card cursor-pointer ${isSelected ? 'selected' : ''}`}
                        onClick={() => handleLoRASelect(lora)}
                      >
                        <div className="card-body">
                          <div className="flex items-start justify-between mb-3">
                            <div className="flex items-center space-x-2">
                              <Zap className="h-4 w-4 text-purple-500" />
                              <span className="badge bg-purple-100 text-purple-800">
                                LoRA
                              </span>
                            </div>
                            <div className="flex items-center space-x-2">
                              {onToggleFavorite && (
                                <button
                                  onClick={(e) => {
                                    e.stopPropagation()
                                    onToggleFavorite(lora)
                                  }}
                                  className={`p-1 rounded transition-colors ${
                                    lora.is_favorite
                                      ? 'text-red-500 hover:text-red-600'
                                      : 'text-gray-400 hover:text-red-500'
                                  }`}
                                  title={lora.is_favorite ? 'Remove from favorites' : 'Add to favorites'}
                                >
                                  <Heart className={`h-4 w-4 ${lora.is_favorite ? 'fill-current' : ''}`} />
                                </button>
                              )}
                              {isSelected && (
                                <Check className="h-5 w-5 text-primary-600" />
                              )}
                            </div>
                          </div>

                          <h3 className="text-lg font-semibold text-gray-900 mb-2">
                            {lora.name}
                          </h3>

                          <p className="text-sm text-gray-600 mb-3">
                            {lora.description}
                          </p>

                          <div className="space-y-2 text-sm text-gray-600">
                            <div className="flex justify-between">
                              <span>Trigger Word:</span>
                              <span className="font-medium text-purple-600">
                                {lora.trigger_word}
                              </span>
                            </div>
                            
                            {lora.scale_range && (
                              <div className="flex justify-between">
                                <span>Scale Range:</span>
                                <span className="font-medium">
                                  {lora.scale_range.min} - {lora.scale_range.max}
                                </span>
                              </div>
                            )}
                          </div>

                          <div className="mt-3 p-2 bg-purple-50 rounded-lg">
                            <p className="text-xs text-purple-800 font-medium mb-1">LoRA Model</p>
                            <p className="text-xs text-purple-700">
                              Will be applied in addition to built-in LoRA
                            </p>
                          </div>
                        </div>
                      </motion.div>
                    )
                  })}
                </div>
                
                {/* Empty state */}
                {getLoRAModelsForTab().length === 0 && (
                  <div className="text-center py-12">
                    <Sparkles className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">
                      {activeTab === 'favorites' ? 'No Favorite LoRA Models' : 'No Additional LoRA Models'}
                    </h3>
                    <p className="text-gray-600">
                      {activeTab === 'favorites' 
                        ? 'Add some LoRA models to your favorites to see them here.'
                        : 'Only the built-in LoRA is available.'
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
