import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  BookOpen, 
  Code, 
  Copy, 
  Check, 
  ExternalLink, 
  Zap, 
  Shield, 
  Clock,
  Globe,
  Terminal,
  FileText,
  ChevronRight,
  ChevronDown
} from 'lucide-react'
import toast from 'react-hot-toast'
import API from '../services/api'
import { ModelsResponse } from '../types/api'

interface CodeExample {
  language: string
  title: string
  code: string
  description?: string
}

interface ApiEndpoint {
  method: string
  path: string
  description: string
  parameters?: Array<{
    name: string
    type: string
    required: boolean
    description: string
    example?: any
  }>
  response?: any
  examples?: CodeExample[]
}

const ApiDocsPage = () => {
  const [copiedCode, setCopiedCode] = useState<string | null>(null)
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['overview', 'authentication', 'quick-start']))
  const [models, setModels] = useState<ModelsResponse | null>(null)
  const [loading, setLoading] = useState(true)

  // Fetch models on component mount
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const modelsData = await API.getModels()
        setModels(modelsData)
      } catch (error) {
        console.error('Failed to fetch models:', error)
        toast.error('Failed to load available models')
      } finally {
        setLoading(false)
      }
    }

    fetchModels()
  }, [])

  const toggleSection = (section: string) => {
    const newExpanded = new Set(expandedSections)
    if (newExpanded.has(section)) {
      newExpanded.delete(section)
    } else {
      newExpanded.add(section)
    }
    setExpandedSections(newExpanded)
  }

  const copyToClipboard = async (code: string, id: string) => {
    try {
      await navigator.clipboard.writeText(code)
      setCopiedCode(id)
      toast.success('Code copied to clipboard!')
      setTimeout(() => setCopiedCode(null), 2000)
    } catch (err) {
      toast.error('Failed to copy code')
    }
  }

  // Generate dynamic endpoints with available models
  const generateEndpoints = (): ApiEndpoint[] => {
    const availableModels = models?.success ? Object.keys(models.models || {}) : []
    const firstModel = availableModels.length > 0 ? availableModels[0] : 'dreamfast-sdxl-1.0'
    
    return [
    {
      method: 'POST',
      path: '/v1/images/generations',
      description: 'Creates an image given a prompt.',
      parameters: [
        {
          name: 'model',
          type: 'string',
          required: true,
          description: 'The model to use for image generation',
          example: firstModel
        },
        {
          name: 'prompt',
          type: 'string',
          required: true,
          description: 'A text description of the desired image(s)',
          example: 'A beautiful sunset over mountains'
        },
        {
          name: 'n',
          type: 'integer',
          required: false,
          description: 'The number of images to generate (1-10)',
          example: 1
        },
        {
          name: 'size',
          type: 'string',
          required: false,
          description: 'The size of the generated images',
          example: '1024x1024'
        },
        {
          name: 'response_format',
          type: 'string',
          required: false,
          description: 'The format in which the generated images are returned',
          example: 'url'
        },
        {
          name: 'quality',
          type: 'string',
          required: false,
          description: 'The quality of the image that will be generated',
          example: 'standard'
        },
        {
          name: 'style',
          type: 'string',
          required: false,
          description: 'The style of the generated images',
          example: 'vivid'
        },
        {
          name: 'user',
          type: 'string',
          required: false,
          description: 'A unique identifier representing your end-user',
          example: 'user-1234'
        }
      ],
      response: {
        created: 1704067200,
        data: [
          {
            url: "https://example.com/generated/image.png",
            revised_prompt: "A beautiful sunset over mountains with enhanced colors"
          }
        ],
        usage: {
          prompt_tokens: 8,
          completion_tokens: 0,
          total_tokens: 8
        }
      },
      examples: [
        {
          language: 'curl',
          title: 'cURL',
          code: `curl -X POST "https://your-dreamfast-instance.com/v1/images/generations" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "${firstModel}",
    "prompt": "A beautiful sunset over mountains",
    "n": 1,
    "size": "1024x1024",
    "response_format": "url",
    "quality": "standard"
  }'`
        },
        {
          language: 'javascript',
          title: 'JavaScript',
          code: `const response = await fetch('https://your-dreamfast-instance.com/v1/images/generations', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: '${firstModel}',
    prompt: 'A beautiful sunset over mountains',
    n: 1,
    size: '1024x1024',
    response_format: 'url',
    quality: 'standard'
  })
});

const data = await response.json();
console.log(data.data[0].url);`
        },
        {
          language: 'python',
          title: 'Python',
          code: `import requests

response = requests.post(
    'https://your-dreamfast-instance.com/v1/images/generations',
    headers={'Content-Type': 'application/json'},
    json={
        'model': '${firstModel}',
        'prompt': 'A beautiful sunset over mountains',
        'n': 1,
        'size': '1024x1024',
        'response_format': 'url',
        'quality': 'standard'
    }
)

data = response.json()
print(data['data'][0]['url'])`
        }
      ]
    }
    ]
  }

  const quickStartExample = `# Quick Start Example
curl -X POST "https://your-dreamfast-instance.com/v1/images/generations" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "${models?.success && Object.keys(models.models || {}).length > 0 ? Object.keys(models.models || {})[0] : 'dreamfast-sdxl-1.0'}",
    "prompt": "A majestic dragon flying over a medieval castle",
    "size": "1024x1024"
  }'`

  const SectionHeader = ({ 
    id, 
    title, 
    icon: Icon, 
    children 
  }: { 
    id: string
    title: string
    icon: any
    children: React.ReactNode 
  }) => {
    const isExpanded = expandedSections.has(id)
    
    return (
      <div className="border border-gray-200 rounded-lg">
        <button
          onClick={() => toggleSection(id)}
          className="w-full px-6 py-4 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
        >
          <div className="flex items-center space-x-3">
            <Icon className="h-5 w-5 text-blue-600" />
            <h2 className="text-lg font-semibold text-gray-900">{title}</h2>
          </div>
          {isExpanded ? (
            <ChevronDown className="h-5 w-5 text-gray-400" />
          ) : (
            <ChevronRight className="h-5 w-5 text-gray-400" />
          )}
        </button>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="px-6 pb-6"
          >
            {children}
          </motion.div>
        )}
      </div>
    )
  }

  const CodeBlock = ({ 
    code, 
    language, 
    title, 
    id 
  }: { 
    code: string
    language: string
    title?: string
    id: string
  }) => (
    <div className="relative">
      {title && (
        <div className="flex items-center justify-between px-4 py-2 bg-gray-100 border-b border-gray-200 rounded-t-lg">
          <span className="text-sm font-medium text-gray-700">{title}</span>
          <button
            onClick={() => copyToClipboard(code, id)}
            className="flex items-center space-x-1 text-sm text-gray-500 hover:text-gray-700 transition-colors"
          >
            {copiedCode === id ? (
              <>
                <Check className="h-4 w-4" />
                <span>Copied!</span>
              </>
            ) : (
              <>
                <Copy className="h-4 w-4" />
                <span>Copy</span>
              </>
            )}
          </button>
        </div>
      )}
      <pre className={`${title ? 'rounded-b-lg' : 'rounded-lg'} bg-gray-900 text-gray-100 p-4 overflow-x-auto`}>
        <code className={`language-${language}`}>{code}</code>
      </pre>
    </div>
  )

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center space-x-3 mb-4">
          <BookOpen className="h-8 w-8 text-blue-600" />
          <h1 className="text-3xl font-bold text-gray-900">API Documentation</h1>
        </div>
        <p className="text-lg text-gray-600">
          DreamFast provides a RESTful API that's compatible with OpenAI's image generation API format. 
          Generate high-quality images using Stable Diffusion models with simple HTTP requests.
        </p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center">
            <Zap className="h-8 w-8 text-yellow-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Fast Generation</p>
              <p className="text-2xl font-bold text-gray-900">~15s</p>
            </div>
          </div>
        </div>
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center">
            <Shield className="h-8 w-8 text-green-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Secure</p>
              <p className="text-2xl font-bold text-gray-900">HTTPS</p>
            </div>
          </div>
        </div>
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center">
            <Globe className="h-8 w-8 text-blue-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">OpenAI Compatible</p>
              <p className="text-2xl font-bold text-gray-900">100%</p>
            </div>
          </div>
        </div>
        <div className="bg-white p-6 rounded-lg border border-gray-200">
          <div className="flex items-center">
            <Clock className="h-8 w-8 text-purple-500" />
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Uptime</p>
              <p className="text-2xl font-bold text-gray-900">99.9%</p>
            </div>
          </div>
        </div>
      </div>

      {/* Documentation Sections */}
      <div className="space-y-6">
        <SectionHeader id="overview" title="Overview" icon={FileText}>
          <div className="space-y-4">
            <p className="text-gray-600">
              DreamFast API is a high-performance image generation service that provides OpenAI-compatible endpoints 
              for creating images using state-of-the-art Stable Diffusion models. Our API supports both SD1.5 and SDXL 
              architectures with advanced features like LoRA support and custom schedulers.
            </p>
            
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h3 className="font-semibold text-blue-900 mb-2">Key Features</h3>
              <ul className="space-y-1 text-blue-800">
                <li>• OpenAI-compatible API format</li>
                <li>• Multiple model architectures (SD1.5, SDXL)</li>
                <li>• LoRA model support for style customization</li>
                <li>• Multiple image sizes and quality options</li>
                <li>• Real-time generation progress</li>
                <li>• Session-based history tracking</li>
              </ul>
            </div>
          </div>
        </SectionHeader>

        <SectionHeader id="authentication" title="Authentication" icon={Shield}>
          <div className="space-y-4">
            <p className="text-gray-600">
              DreamFast API uses session-based authentication. Each request is automatically associated with a session, 
              and you can optionally provide a user identifier for tracking purposes.
            </p>
            
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <h3 className="font-semibold text-yellow-900 mb-2">Note</h3>
              <p className="text-yellow-800">
                Currently, DreamFast API doesn't require API keys for authentication. All requests are handled 
                through session management. This may change in future versions for production deployments.
              </p>
            </div>
          </div>
        </SectionHeader>

        <SectionHeader id="quick-start" title="Quick Start" icon={Zap}>
          <div className="space-y-4">
            <p className="text-gray-600">
              Get started with DreamFast API in minutes. Here's a simple example to generate your first image:
            </p>
            
            <CodeBlock
              code={quickStartExample}
              language="bash"
              title="Generate Your First Image"
              id="quick-start-example"
            />
            
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <h3 className="font-semibold text-green-900 mb-2">Response</h3>
              <pre className="text-green-800 text-sm overflow-x-auto">
{`{
  "created": 1704067200,
  "data": [
    {
      "url": "https://your-dreamfast-instance.com/public/generated/dreamfast-2024-01-01T12-00-00-000Z.png",
      "revised_prompt": "A majestic dragon flying over a medieval castle with enhanced details"
    }
  ],
  "usage": {
    "prompt_tokens": 8,
    "completion_tokens": 0,
    "total_tokens": 8
  }
}`}
              </pre>
            </div>
          </div>
        </SectionHeader>

        <SectionHeader id="endpoints" title="API Endpoints" icon={Terminal}>
          <div className="space-y-8">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
              <h3 className="font-semibold text-blue-900 mb-2">OpenAI-Compatible API</h3>
              <p className="text-blue-800 text-sm">
                DreamFast now uses only OpenAI-compatible endpoints. 
              </p>
            </div>
            
            {generateEndpoints().map((endpoint, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-6">
                <div className="flex items-center space-x-3 mb-4">
                  <span className={`px-2 py-1 text-xs font-semibold rounded ${
                    endpoint.method === 'POST' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'
                  }`}>
                    {endpoint.method}
                  </span>
                  <code className="text-lg font-mono bg-gray-100 px-3 py-1 rounded">
                    {endpoint.path}
                  </code>
                </div>
                
                <p className="text-gray-600 mb-6">{endpoint.description}</p>
                
                {endpoint.parameters && (
                  <div className="mb-6">
                    <h4 className="font-semibold text-gray-900 mb-3">Parameters</h4>
                    <div className="overflow-x-auto">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Parameter</th>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Required</th>
                            <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {endpoint.parameters.map((param, paramIndex) => (
                            <tr key={paramIndex}>
                              <td className="px-4 py-2">
                                <code className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                                  {param.name}
                                </code>
                              </td>
                              <td className="px-4 py-2 text-sm text-gray-600">{param.type}</td>
                              <td className="px-4 py-2">
                                <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded ${
                                  param.required 
                                    ? 'bg-red-100 text-red-800' 
                                    : 'bg-gray-100 text-gray-800'
                                }`}>
                                  {param.required ? 'Required' : 'Optional'}
                                </span>
                              </td>
                              <td className="px-4 py-2 text-sm text-gray-600">{param.description}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
                
                {endpoint.examples && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-3">Examples</h4>
                    <div className="space-y-4">
                      {endpoint.examples.map((example, exampleIndex) => (
                        <CodeBlock
                          key={exampleIndex}
                          code={example.code}
                          language={example.language}
                          title={example.title}
                          id={`${endpoint.path}-${example.language}`}
                        />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </SectionHeader>

        <SectionHeader id="available-models" title="Available Models" icon={Zap}>
          <div className="space-y-6">
            {loading ? (
              <div className="flex items-center justify-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                <span className="ml-3 text-gray-600">Loading available models...</span>
              </div>
            ) : models?.success && models.models ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {Object.entries(models.models).map(([modelName, modelInfo]) => (
                  <div key={modelName} className="border border-gray-200 rounded-lg p-4 bg-gray-50">
                    <h3 className="font-semibold text-gray-900 mb-2">{modelName}</h3>
                    <div className="space-y-2 text-sm text-gray-600">
                      <p><span className="font-medium">Architecture:</span> {modelInfo.architecture}</p>
                      <p><span className="font-medium">Size:</span> {modelInfo.size_gb?.toFixed(2)} GB</p>
                      {modelInfo.is_fallback && (
                        <p className="text-blue-600 font-medium">⭐ Default Model</p>
                      )}
                      <p><span className="font-medium">Recommended Steps:</span> {modelInfo.recommended_steps?.default || 'N/A'}</p>
                      <p><span className="font-medium">Recommended CFG:</span> {modelInfo.recommended_cfg?.default || 'N/A'}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8 text-gray-600">
                <p>Failed to load available models. Please check your connection.</p>
              </div>
            )}
          </div>
        </SectionHeader>

        <SectionHeader id="error-handling" title="Error Handling" icon={Shield}>
          <div className="space-y-4">
            <p className="text-gray-600">
              DreamFast API uses standard HTTP status codes and returns errors in OpenAI-compatible format.
            </p>
            
            <div className="space-y-4">
              <div className="border border-red-200 rounded-lg p-4 bg-red-50">
                <h4 className="font-semibold text-red-900 mb-2">400 Bad Request</h4>
                <pre className="text-red-800 text-sm">
{`{
  "error": {
    "message": "Invalid size. Must be one of: 256x256, 512x512, 1024x1024, 1024x1792, 1792x1024",
    "type": "invalid_request_error",
    "code": null,
    "param": "size"
  }
}`}
                </pre>
              </div>
              
              <div className="border border-red-200 rounded-lg p-4 bg-red-50">
                <h4 className="font-semibold text-red-900 mb-2">500 Internal Server Error</h4>
                <pre className="text-red-800 text-sm">
{`{
  "error": {
    "message": "Image generation failed: Out of memory",
    "type": "server_error",
    "code": "internal_error",
    "param": null
  }
}`}
                </pre>
              </div>
            </div>
          </div>
        </SectionHeader>

        <SectionHeader id="rate-limits" title="Rate Limits" icon={Clock}>
          <div className="space-y-4">
            <p className="text-gray-600">
              DreamFast API implements rate limiting to ensure fair usage and system stability.
            </p>
            
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h3 className="font-semibold text-blue-900 mb-2">Current Limits</h3>
              <ul className="space-y-1 text-blue-800">
                <li>• <strong>100 requests per hour</strong> per session</li>
                <li>• <strong>10 concurrent generations</strong> per session</li>
                <li>• <strong>5MB maximum</strong> image size</li>
                <li>• <strong>4000 characters</strong> maximum prompt length</li>
              </ul>
            </div>
            
            <p className="text-sm text-gray-500">
              Rate limit information is included in response headers:
            </p>
            <pre className="bg-gray-100 p-3 rounded text-sm">
{`X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1704070800`}
            </pre>
          </div>
        </SectionHeader>

        <SectionHeader id="models" title="Available Models" icon={Code}>
          <div className="space-y-4">
            <p className="text-gray-600">
              DreamFast supports multiple model architectures optimized for different use cases.
            </p>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold text-gray-900 mb-2">SDXL Models</h4>
                <ul className="space-y-1 text-gray-600 text-sm">
                  <li>• <code>dreamfast-sdxl-1.0</code> - High-quality general purpose</li>
                  <li>• <code>dreamfast-sdxl-anime</code> - Anime/manga style</li>
                  <li>• <code>dreamfast-sdxl-realistic</code> - Photorealistic</li>
                </ul>
                <p className="text-xs text-gray-500 mt-2">
                  Recommended sizes: 1024x1024, 1024x1792, 1792x1024
                </p>
              </div>
              
              <div className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold text-gray-900 mb-2">SD1.5 Models</h4>
                <ul className="space-y-1 text-gray-600 text-sm">
                  <li>• <code>dreamfast-sd15-1.0</code> - Fast general purpose</li>
                  <li>• <code>dreamfast-sd15-anime</code> - Anime style</li>
                  <li>• <code>dreamfast-sd15-realistic</code> - Realistic portraits</li>
                </ul>
                <p className="text-xs text-gray-500 mt-2">
                  Recommended sizes: 512x512, 256x256
                </p>
              </div>
            </div>
          </div>
        </SectionHeader>

        <SectionHeader id="support" title="Support & Resources" icon={ExternalLink}>
          <div className="space-y-4">
            <p className="text-gray-600">
              Need help? Here are some resources to get you started:
            </p>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold text-gray-900 mb-2">Documentation</h4>
                <ul className="space-y-1 text-gray-600 text-sm">
                  <li>• <a href="/docs" className="text-blue-600 hover:underline">Interactive API Docs</a></li>
                  <li>• <a href="/redoc" className="text-blue-600 hover:underline">ReDoc Documentation</a></li>
                  <li>• <a href="/status" className="text-blue-600 hover:underline">System Status</a></li>
                </ul>
              </div>
              
              <div className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold text-gray-900 mb-2">Examples</h4>
                <ul className="space-y-1 text-gray-600 text-sm">
                  <li>• <a href="/gallery" className="text-blue-600 hover:underline">Gallery</a> - See generated images</li>
                  <li>• <a href="/models" className="text-blue-600 hover:underline">Models</a> - Available models</li>
                  <li>• <a href="/" className="text-blue-600 hover:underline">Generate</a> - Try the web interface</li>
                </ul>
              </div>
            </div>
          </div>
        </SectionHeader>
      </div>
    </div>
  )
}

export default ApiDocsPage
