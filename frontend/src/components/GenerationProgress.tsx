import { motion } from 'framer-motion'
import { CheckCircle, XCircle, Loader2, Zap, Sparkles, Cpu } from 'lucide-react'

interface GenerationProgressProps {
  progress: number
  currentStep: string
  error: string | null
}

export default function GenerationProgress({ progress, currentStep, error }: GenerationProgressProps) {
  const getStepIcon = () => {
    if (error) return <XCircle className="h-5 w-5 text-red-500" />
    if (progress >= 100) return <CheckCircle className="h-5 w-5 text-green-500" />
    return <Loader2 className="h-5 w-5 text-primary-500 animate-spin" />
  }

  const getStepColor = () => {
    if (error) return 'text-red-600'
    if (progress >= 100) return 'text-green-600'
    return 'text-primary-600'
  }

  const getProgressColor = () => {
    if (error) return 'bg-red-500'
    if (progress >= 100) return 'bg-green-500'
    return 'bg-primary-500'
  }

  const getStepDetails = () => {
    if (currentStep.includes('Starting') || currentStep.includes('Initializing')) {
      return { icon: <Zap className="h-4 w-4" />, label: 'Initializing' }
    }
    if (currentStep.includes('inference') || currentStep.includes('generating')) {
      return { icon: <Cpu className="h-4 w-4" />, label: 'Generating' }
    }
    if (currentStep.includes('waifu2x') || currentStep.includes('enhancement')) {
      return { icon: <Sparkles className="h-4 w-4" />, label: 'Enhancing' }
    }
    if (currentStep.includes('complete')) {
      return { icon: <CheckCircle className="h-4 w-4" />, label: 'Complete' }
    }
    return { icon: <Loader2 className="h-4 w-4" />, label: 'Processing' }
  }

  const stepDetails = getStepDetails()

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="card"
    >
      <div className="card-header">
        <h3 className="text-lg font-semibold text-gray-900 flex items-center">
          {getStepIcon()}
          <span className="ml-2">Generation Progress</span>
        </h3>
      </div>
      
      <div className="card-body space-y-4">
        {/* Progress Bar */}
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-sm font-medium text-gray-700">
              {stepDetails.label}
            </span>
            <span className={`text-sm font-medium ${getStepColor()}`}>
              {Math.round(progress)}%
            </span>
          </div>
          
          <div className="progress-bar">
            <motion.div
              className={`progress-fill ${getProgressColor()}`}
              initial={{ width: 0 }}
              animate={{ width: `${progress}%` }}
              transition={{ duration: 0.5, ease: "easeOut" }}
            />
          </div>
        </div>

        {/* Current Step */}
        <div className="flex items-center space-x-3">
          <div className="flex-shrink-0">
            {stepDetails.icon}
          </div>
          <div className="flex-1 min-w-0">
            <p className={`text-sm font-medium ${getStepColor()}`}>
              {currentStep}
            </p>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="p-3 bg-red-50 border border-red-200 rounded-lg"
          >
            <div className="flex items-start space-x-2">
              <XCircle className="h-5 w-5 text-red-500 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-sm font-medium text-red-800">Generation Failed</p>
                <p className="text-sm text-red-700 mt-1">{error}</p>
              </div>
            </div>
          </motion.div>
        )}

        {/* Progress Steps */}
        <div className="space-y-2">
          <div className="flex items-center space-x-2 text-xs text-gray-600">
            <div className={`w-2 h-2 rounded-full ${progress >= 10 ? 'bg-green-500' : 'bg-gray-300'}`} />
            <span>Initialization</span>
          </div>
          <div className="flex items-center space-x-2 text-xs text-gray-600">
            <div className={`w-2 h-2 rounded-full ${progress >= 70 ? 'bg-green-500' : progress >= 10 ? 'bg-primary-500' : 'bg-gray-300'}`} />
            <span>Inference</span>
          </div>
          <div className="flex items-center space-x-2 text-xs text-gray-600">
            <div className={`w-2 h-2 rounded-full ${progress >= 90 ? 'bg-green-500' : progress >= 70 ? 'bg-primary-500' : 'bg-gray-300'}`} />
            <span>Enhancement</span>
          </div>
          <div className="flex items-center space-x-2 text-xs text-gray-600">
            <div className={`w-2 h-2 rounded-full ${progress >= 100 ? 'bg-green-500' : 'bg-gray-300'}`} />
            <span>Complete</span>
          </div>
        </div>

        {/* Tips */}
        {!error && progress < 100 && (
          <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-start space-x-2">
              <div className="flex-shrink-0">
                <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse mt-2" />
              </div>
              <div>
                <p className="text-sm font-medium text-blue-800">Tip</p>
                <p className="text-sm text-blue-700 mt-1">
                  {progress < 10 && "Initializing the model and preparing for generation..."}
                  {progress >= 10 && progress < 70 && "Generating your image using AI diffusion..."}
                  {progress >= 70 && progress < 90 && "Applying waifu2x enhancement..."}
                  {progress >= 90 && progress < 100 && "Finalizing your image..."}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </motion.div>
  )
}
