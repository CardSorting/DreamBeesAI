import { useState, useEffect, useRef, useMemo } from 'react'
import { RefreshCw, Download, Loader2, CheckCircle, XCircle, Upload, Trash2, Search, Filter, SortAsc, SortDesc } from 'lucide-react'
import toast from 'react-hot-toast'
import DreamBeesArtAPIAdapterAdapter from '../services/api-adapter'
import { ModelInfo } from '../types/api'
import ModelSelector from '../components/ModelSelector'

export default function ModelsPage() {
  const [models, setModels] = useState<ModelInfo[]>([])
  const [selectedModel, setSelectedModel] = useState<ModelInfo | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isLoadingModel, setIsLoadingModel] = useState(false)
  const [isSwitchingModel, setIsSwitchingModel] = useState(false)
  const [error, setError] = useState<string | null>(null)
  
  // Upload-related state
  const [isUploading, setIsUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [modelType, setModelType] = useState<string>('SDXL')
  const [showUploadDialog, setShowUploadDialog] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  // Filtering and sorting state
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedArchitectures, setSelectedArchitectures] = useState<string[]>([])
  const [sizeRange, setSizeRange] = useState<{ min: number; max: number }>({ min: 0, max: 20 })
  const [sortBy, setSortBy] = useState<'name' | 'size' | 'architecture'>('name')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')
  const [showFilters, setShowFilters] = useState(false)

  // Load models on component mount
  useEffect(() => {
    loadModels()
  }, [])

  const loadModels = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const response = await DreamBeesArtAPIAdapter.getModels()
      const modelList = Object.values(response.models)
      setModels(modelList)
      
      // Try to get current model info
      try {
        const status = await DreamBeesArtAPIAdapter.getStatus()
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
      const result = await DreamBeesArtAPIAdapter.switchModel({ model_name: selectedModel.name })
      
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
      const result = await DreamBeesArtAPIAdapter.loadModel(selectedModel.name)
      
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

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (file) {
      // Validate file type
      if (!file.name.endsWith('.safetensors')) {
        toast.error('Only .safetensors files are supported')
        return
      }
      
      // Validate file size (max 10GB)
      const maxSize = 10 * 1024 * 1024 * 1024 // 10GB
      if (file.size > maxSize) {
        toast.error('File size too large. Maximum size is 10GB')
        return
      }
      
      setSelectedFile(file)
      setShowUploadDialog(true)
    }
  }

  const handleUpload = async () => {
    if (!selectedFile) {
      toast.error('Please select a file first')
      return
    }

    try {
      setIsUploading(true)
      setUploadProgress(0)
      
      const result = await DreamBeesArtAPIAdapter.uploadModel(
        selectedFile,
        modelType,
        (progress) => setUploadProgress(progress)
      )
      
      if (result.success) {
        toast.success(result.message || 'Model uploaded successfully')
        setShowUploadDialog(false)
        setSelectedFile(null)
        setUploadProgress(0)
        // Refresh the models list
        await loadModels()
      } else {
        toast.error(result.error || 'Failed to upload model')
      }
    } catch (error) {
      console.error('Failed to upload model:', error)
      toast.error(error instanceof Error ? error.message : 'Failed to upload model')
    } finally {
      setIsUploading(false)
    }
  }

  const handleDeleteModel = async (modelName: string) => {
    if (!confirm(`Are you sure you want to delete the model "${modelName}"? This action cannot be undone.`)) {
      return
    }

    try {
      const result = await DreamBeesArtAPIAdapter.deleteModel(modelName)
      
      if (result.success) {
        toast.success(result.message || 'Model deleted successfully')
        // Refresh the models list
        await loadModels()
        // Clear selection if deleted model was selected
        if (selectedModel?.name === modelName) {
          setSelectedModel(null)
        }
      } else {
        toast.error(result.error || 'Failed to delete model')
      }
    } catch (error) {
      console.error('Failed to delete model:', error)
      toast.error(error instanceof Error ? error.message : 'Failed to delete model')
    }
  }

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  // Get available architectures
  const availableArchitectures = useMemo(() => {
    const archs = [...new Set(models.map(model => model.architecture))]
    return archs.sort()
  }, [models])

  // Filtered and sorted models
  const filteredModels = useMemo(() => {
    let filtered = models

    // Search filter
    if (searchQuery) {
      filtered = filtered.filter(model =>
        model.name.toLowerCase().includes(searchQuery.toLowerCase())
      )
    }

    // Architecture filter
    if (selectedArchitectures.length > 0) {
      filtered = filtered.filter(model =>
        selectedArchitectures.includes(model.architecture)
      )
    }

    // Size filter
    filtered = filtered.filter(model =>
      model.size_gb >= sizeRange.min && model.size_gb <= sizeRange.max
    )

    // Sort
    filtered.sort((a, b) => {
      let comparison = 0
      
      switch (sortBy) {
        case 'name':
          comparison = a.name.localeCompare(b.name)
          break
        case 'size':
          comparison = a.size_gb - b.size_gb
          break
        case 'architecture':
          comparison = a.architecture.localeCompare(b.architecture)
          break
      }
      
      return sortOrder === 'asc' ? comparison : -comparison
    })

    return filtered
  }, [models, searchQuery, selectedArchitectures, sizeRange, sortBy, sortOrder])

  // Get max size for range slider
  const maxModelSize = useMemo(() => {
    return Math.max(...models.map(model => model.size_gb), 0)
  }, [models])

  // Reset filters
  const resetFilters = () => {
    setSearchQuery('')
    setSelectedArchitectures([])
    setSizeRange({ min: 0, max: maxModelSize })
    setSortBy('name')
    setSortOrder('asc')
  }

  // Toggle architecture filter
  const toggleArchitecture = (architecture: string) => {
    setSelectedArchitectures(prev =>
      prev.includes(architecture)
        ? prev.filter(arch => arch !== architecture)
        : [...prev, architecture]
    )
  }

  const getArchitectureStats = () => {
    const stats = models.reduce((acc, model) => {
      acc[model.architecture] = (acc[model.architecture] || 0) + 1
      return acc
    }, {} as Record<string, number>)
    return stats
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
        <div className="flex gap-3">
          <button 
            onClick={() => fileInputRef.current?.click()} 
            className="btn-primary"
            disabled={isUploading}
          >
            <Upload className="h-4 w-4 mr-2" />
            Upload Model
          </button>
          <button onClick={loadModels} className="btn-outline">
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </button>
        </div>
      </div>

      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".safetensors"
        onChange={handleFileSelect}
        className="hidden"
      />

      {/* Search and Filter Bar */}
      <div className="card">
        <div className="card-body">
          <div className="flex flex-col lg:flex-row gap-4">
            {/* Search */}
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search models by name..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                />
              </div>
            </div>

            {/* Filter Toggle */}
            <button
              onClick={() => setShowFilters(!showFilters)}
              className={`px-4 py-2 rounded-lg border transition-colors flex items-center space-x-2 ${
                showFilters || selectedArchitectures.length > 0 || sizeRange.min > 0 || sizeRange.max < maxModelSize
                  ? 'bg-primary-50 border-primary-300 text-primary-700'
                  : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
              }`}
            >
              <Filter className="h-4 w-4" />
              <span>Filters</span>
              {(selectedArchitectures.length > 0 || sizeRange.min > 0 || sizeRange.max < maxModelSize) && (
                <span className="bg-primary-600 text-white text-xs rounded-full px-2 py-0.5">
                  {selectedArchitectures.length + (sizeRange.min > 0 || sizeRange.max < maxModelSize ? 1 : 0)}
                </span>
              )}
            </button>

            {/* Sort */}
            <div className="flex items-center space-x-2">
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as 'name' | 'size' | 'architecture')}
                className="px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="name">Sort by Name</option>
                <option value="size">Sort by Size</option>
                <option value="architecture">Sort by Architecture</option>
              </select>
              <button
                onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
                className="p-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                title={`Sort ${sortOrder === 'asc' ? 'Descending' : 'Ascending'}`}
              >
                {sortOrder === 'asc' ? <SortAsc className="h-4 w-4" /> : <SortDesc className="h-4 w-4" />}
              </button>
            </div>
          </div>

          {/* Advanced Filters */}
          {showFilters && (
            <div className="mt-4 pt-4 border-t border-gray-200">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Architecture Filter */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Architecture
                  </label>
                  <div className="flex flex-wrap gap-2">
                    {availableArchitectures.map((arch) => (
                      <button
                        key={arch}
                        onClick={() => toggleArchitecture(arch)}
                        className={`px-3 py-1 rounded-full text-sm transition-colors ${
                          selectedArchitectures.includes(arch)
                            ? 'bg-primary-600 text-white'
                            : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                        }`}
                      >
                        {arch.toUpperCase()}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Size Filter */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Size Range: {sizeRange.min.toFixed(1)} - {sizeRange.max.toFixed(1)} GB
                  </label>
                  <div className="space-y-2">
                    <input
                      type="range"
                      min="0"
                      max={maxModelSize}
                      step="0.1"
                      value={sizeRange.min}
                      onChange={(e) => setSizeRange(prev => ({ ...prev, min: parseFloat(e.target.value) }))}
                      className="w-full"
                    />
                    <input
                      type="range"
                      min="0"
                      max={maxModelSize}
                      step="0.1"
                      value={sizeRange.max}
                      onChange={(e) => setSizeRange(prev => ({ ...prev, max: parseFloat(e.target.value) }))}
                      className="w-full"
                    />
                  </div>
                </div>
              </div>

              {/* Reset Filters */}
              <div className="mt-4 flex justify-end">
                <button
                  onClick={resetFilters}
                  className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800 transition-colors"
                >
                  Reset Filters
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">
              {filteredModels.length}
              {filteredModels.length !== models.length && (
                <span className="text-sm text-gray-500">/{models.length}</span>
              )}
            </div>
            <div className="text-sm text-gray-600">Models</div>
          </div>
        </div>
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">
              {filteredModels.reduce((total, model) => total + model.size_gb, 0).toFixed(1)} GB
            </div>
            <div className="text-sm text-gray-600">Total Size</div>
          </div>
        </div>
        <div className="card">
          <div className="card-body text-center">
            <div className="text-2xl font-bold text-primary-600">
              {[...new Set(filteredModels.map(model => model.architecture))].length}
            </div>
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
          {filteredModels.length === 0 ? (
            <div className="text-center py-12">
              <Search className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">No Models Found</h3>
              <p className="text-gray-600 mb-4">
                {searchQuery || selectedArchitectures.length > 0 || sizeRange.min > 0 || sizeRange.max < maxModelSize
                  ? 'No models match your current filters. Try adjusting your search criteria.'
                  : 'No models are available. Please check your model directory and restart the server.'
                }
              </p>
              {(searchQuery || selectedArchitectures.length > 0 || sizeRange.min > 0 || sizeRange.max < maxModelSize) && (
                <button
                  onClick={resetFilters}
                  className="btn-outline"
                >
                  Clear Filters
                </button>
              )}
            </div>
          ) : (
            <ModelSelector
              models={filteredModels}
              selectedModel={selectedModel}
              onModelSelect={handleModelSelect}
            />
          )}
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
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-gray-900">Model Information</h2>
              <button
                onClick={() => handleDeleteModel(selectedModel.name)}
                className="btn-outline text-red-600 border-red-300 hover:bg-red-50 hover:border-red-400"
                title="Delete this model"
              >
                <Trash2 className="h-4 w-4 mr-2" />
                Delete
              </button>
            </div>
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

      {/* Upload Dialog */}
      {showUploadDialog && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Upload Model</h2>
            
            {selectedFile && (
              <div className="space-y-4">
                {/* File Info */}
                <div className="p-4 bg-gray-50 rounded-lg">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="font-medium text-gray-900">{selectedFile.name}</p>
                      <p className="text-sm text-gray-600">{formatFileSize(selectedFile.size)}</p>
                    </div>
                    <button
                      onClick={() => {
                        setSelectedFile(null)
                        setShowUploadDialog(false)
                      }}
                      className="text-gray-400 hover:text-gray-600"
                    >
                      <XCircle className="h-5 w-5" />
                    </button>
                  </div>
                </div>

                {/* Model Type Selection */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Model Type
                  </label>
                  <select
                    value={modelType}
                    onChange={(e) => setModelType(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                    disabled={isUploading}
                  >
                    <option value="SDXL">SDXL Models</option>
                    <option value="SD15">SD1.5 Models</option>
                    <option value="VPRED">V-prediction Models</option>
                    <option value="LoRA">LoRA Models</option>
                  </select>
                  <p className="text-xs text-gray-500 mt-1">
                    {modelType === 'LoRA' 
                      ? 'LoRA models will be saved to SDXL/LoRA directory'
                      : `${modelType} models will be saved to ${modelType} directory`
                    }
                  </p>
                </div>

                {/* Upload Progress */}
                {isUploading && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Uploading...</span>
                      <span className="text-sm text-gray-500">{uploadProgress}%</span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${uploadProgress}%` }}
                      ></div>
                    </div>
                  </div>
                )}

                {/* Action Buttons */}
                <div className="flex gap-3 pt-4">
                  <button
                    onClick={() => {
                      setShowUploadDialog(false)
                      setSelectedFile(null)
                    }}
                    className="flex-1 px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
                    disabled={isUploading}
                  >
                    Cancel
                  </button>
                  <button
                    onClick={handleUpload}
                    disabled={isUploading}
                    className="flex-1 px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
                  >
                    {isUploading ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Uploading...
                      </>
                    ) : (
                      <>
                        <Upload className="h-4 w-4 mr-2" />
                        Upload
                      </>
                    )}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
