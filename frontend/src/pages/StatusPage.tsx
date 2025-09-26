import { useState, useEffect } from 'react'
import { 
  RefreshCw, 
  Loader2, 
  Cpu, 
  HardDrive, 
  Clock,
  Activity,
  CheckCircle,
  XCircle,
  AlertTriangle,
  Timer,
  PlayCircle
} from 'lucide-react'
import toast from 'react-hot-toast'
import DreamBeesArtAPIAdapterAdapter from '../services/api-adapter'
import { SystemStatus, HealthCheck } from '../types/api'

export default function StatusPage() {
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null)
  const [healthCheck, setHealthCheck] = useState<HealthCheck | null>(null)
  const [queueStatus, setQueueStatus] = useState<QueueStatusResponse | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null)

  const loadStatus = async () => {
    try {
      setIsLoading(true)
      
      // Load system status and queue status in parallel
      const [status, queue] = await Promise.all([
        DreamBeesArtAPIAdapter.getStatus(),
        DreamBeesArtAPIAdapter.getQueueStatus()
      ])
      
      setSystemStatus(status)
      setQueueStatus(queue)
      
      // Create a health check object from status data
      setHealthCheck({
        status: status.pipeline_loaded ? 'healthy' : 'loading',
        pipeline_loaded: status.pipeline_loaded,
        current_model: status.current_model,
        memory_usage_mb: status.memory_usage_mb,
        available_models: status.available_models?.length || 0,
        device: status.device,
        uptime_seconds: status.uptime_seconds
      })
      setLastUpdate(new Date())
    } catch (error) {
      console.error('Failed to load status:', error)
      toast.error('Failed to load system status')
    } finally {
      setIsLoading(false)
    }
  }

  useEffect(() => {
    loadStatus()
    
    // Auto-refresh every 2 minutes (reduced from 30 seconds)
    const interval = setInterval(loadStatus, 120000)
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'healthy':
        return 'text-green-600'
      case 'loading':
        return 'text-yellow-600'
      case 'unhealthy':
        return 'text-red-600'
      default:
        return 'text-gray-600'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status.toLowerCase()) {
      case 'healthy':
        return <CheckCircle className="h-5 w-5 text-green-600" />
      case 'loading':
        return <Loader2 className="h-5 w-5 text-yellow-600 animate-spin" />
      case 'unhealthy':
        return <XCircle className="h-5 w-5 text-red-600" />
      default:
        return <AlertTriangle className="h-5 w-5 text-gray-600" />
    }
  }

  const formatUptime = (seconds: number) => {
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = Math.floor(seconds % 60)
    
    if (hours > 0) {
      return `${hours}h ${minutes}m ${secs}s`
    } else if (minutes > 0) {
      return `${minutes}m ${secs}s`
    } else {
      return `${secs}s`
    }
  }

  const formatMemory = (mb: number) => {
    if (mb >= 1024) {
      return `${(mb / 1024).toFixed(1)} GB`
    }
    return `${mb.toFixed(0)} MB`
  }

  if (isLoading && !systemStatus) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <Loader2 className="h-8 w-8 animate-spin text-primary-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">Loading System Status</h3>
          <p className="text-gray-600">Checking system health and performance...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">System Status</h1>
          <p className="text-gray-600">Monitor system health and performance</p>
        </div>
        <button onClick={loadStatus} className="btn-outline">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </button>
      </div>

      {/* System Health Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                {healthCheck ? getStatusIcon(healthCheck.status) : <Loader2 className="h-5 w-5 animate-spin" />}
              </div>
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-900">System Health</p>
                <p className={`text-lg font-semibold ${healthCheck ? getStatusColor(healthCheck.status) : 'text-gray-500'}`}>
                  {healthCheck?.status || 'Checking...'}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <Cpu className="h-5 w-5 text-primary-600" />
              </div>
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-900">Device</p>
                <p className="text-lg font-semibold text-gray-900">
                  {systemStatus?.device || healthCheck?.device || 'Unknown'}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-body">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <Clock className="h-5 w-5 text-primary-600" />
              </div>
              <div className="ml-3">
                <p className="text-sm font-medium text-gray-900">Uptime</p>
                <p className="text-lg font-semibold text-gray-900">
                  {formatUptime(systemStatus?.uptime_seconds || healthCheck?.uptime_seconds || 0)}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Queue Status */}
      <div className="card">
        <div className="card-header">
          <h2 className="text-lg font-semibold text-gray-900 flex items-center">
            <Activity className="h-5 w-5 mr-2" />
            Task Queue Status
          </h2>
        </div>
        <div className="card-body">
          {queueStatus ? (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <PlayCircle className="h-6 w-6 text-green-600" />
                </div>
                <p className="text-2xl font-bold text-green-600">
                  {queueStatus.queue_stats?.total_active || 0}
                </p>
                <p className="text-sm text-gray-600">Active Tasks</p>
              </div>
              
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <Timer className="h-6 w-6 text-yellow-600" />
                </div>
                <p className="text-2xl font-bold text-yellow-600">
                  {queueStatus.queue_stats?.total_pending || 0}
                </p>
                <p className="text-sm text-gray-600">Pending Tasks</p>
              </div>
              
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <CheckCircle className="h-6 w-6 text-blue-600" />
                </div>
                <p className="text-2xl font-bold text-blue-600">
                  {queueStatus.queue_stats?.total_completed || 0}
                </p>
                <p className="text-sm text-gray-600">Completed</p>
              </div>
              
              <div className="text-center">
                <div className="flex items-center justify-center mb-2">
                  <XCircle className="h-6 w-6 text-red-600" />
                </div>
                <p className="text-2xl font-bold text-red-600">
                  {queueStatus.queue_stats?.total_failed || 0}
                </p>
                <p className="text-sm text-gray-600">Failed</p>
              </div>
            </div>
          ) : (
            <div className="text-center py-8">
              <Loader2 className="h-8 w-8 animate-spin text-primary-600 mx-auto mb-4" />
              <p className="text-gray-600">Loading queue status...</p>
            </div>
          )}
        </div>
      </div>

      {/* Memory Usage */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center">
              <HardDrive className="h-5 w-5 mr-2" />
              Memory Usage
            </h2>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-600">Current Usage</span>
                  <span className="font-medium">{formatMemory(systemStatus?.memory_usage_mb || 0)}</span>
                </div>
                <div className="progress-bar">
                  <div 
                    className="progress-fill bg-primary-500"
                    style={{ 
                      width: `${Math.min(100, ((systemStatus?.memory_usage_mb || 0) / 8192) * 100)}%` 
                    }}
                  />
                </div>
              </div>
              
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="text-gray-600">Peak Usage:</span>
                  <span className="ml-2 font-medium">{formatMemory(systemStatus?.stats.peak_memory_mb || 0)}</span>
                </div>
                <div>
                  <span className="text-gray-600">Model Loading:</span>
                  <span className="ml-2 font-medium">{systemStatus?.stats.memory_usage_mb.toFixed(0) || 0} MB</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center">
              <Activity className="h-5 w-5 mr-2" />
              Performance Stats
            </h2>
          </div>
          <div className="card-body">
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Model Loading Time:</span>
                <span className="font-medium">{systemStatus?.stats.model_loading_time.toFixed(2)}s</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Avg Inference Time:</span>
                <span className="font-medium">{systemStatus?.stats.inference_time.toFixed(2)}s</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Total Time:</span>
                <span className="font-medium">{systemStatus?.stats.total_time.toFixed(2)}s</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Model Information */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900">Model Status</h2>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">Pipeline Loaded:</span>
                <span className={`badge ${systemStatus?.pipeline_loaded ? 'badge-success' : 'badge-error'}`}>
                  {systemStatus?.pipeline_loaded ? 'Yes' : 'No'}
                </span>
              </div>
              
              <div>
                <span className="text-sm text-gray-600">Current Model:</span>
                <p className="text-sm font-medium text-gray-900 mt-1">
                  {systemStatus?.current_model || 'None'}
                </p>
              </div>
              
              <div>
                <span className="text-sm text-gray-600">Fallback Model:</span>
                <p className="text-sm font-medium text-gray-900 mt-1">
                  {systemStatus?.fallback_model || 'None'}
                </p>
              </div>
              
              <div>
                <span className="text-sm text-gray-600">Available Models:</span>
                <p className="text-sm font-medium text-gray-900 mt-1">
                  {systemStatus?.available_models?.length || 0} models
                </p>
                {systemStatus?.available_models && systemStatus.available_models.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {systemStatus.available_models.slice(0, 5).map((model) => (
                      <span key={model} className="badge badge-secondary text-xs">
                        {model}
                      </span>
                    ))}
                    {systemStatus.available_models.length > 5 && (
                      <span className="badge badge-secondary text-xs">
                        +{systemStatus.available_models.length - 5} more
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="text-lg font-semibold text-gray-900">LoRA Status</h2>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">LoRA Loaded:</span>
                <span className={`badge ${systemStatus?.lora_loaded ? 'badge-success' : 'badge-secondary'}`}>
                  {systemStatus?.lora_loaded ? 'Yes' : 'No'}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Last Update */}
      {lastUpdate && (
        <div className="text-center text-sm text-gray-500">
          Last updated: {lastUpdate.toLocaleTimeString()}
        </div>
      )}
    </div>
  )
}
