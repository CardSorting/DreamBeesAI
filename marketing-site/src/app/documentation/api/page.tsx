"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Code, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Terminal,
  Zap,
  Settings,
  Key,
  Book,
  Play,
  Download
} from "lucide-react";
import Link from "next/link";

const apiFeatures = [
  {
    feature: "RESTful API",
    icon: Code,
    description: "Standard HTTP API for easy integration",
    benefits: [
      "JSON request/response format",
      "Standard HTTP status codes",
      "RESTful endpoint design",
      "Cross-platform compatibility"
    ]
  },
  {
    feature: "Real-time Streaming",
    icon: Zap,
    description: "Stream generation progress in real-time",
    benefits: [
      "Live progress updates",
      "WebSocket support",
      "Low latency communication",
      "Interactive user experience"
    ]
  },
  {
    feature: "Batch Processing",
    icon: Settings,
    description: "Process multiple requests efficiently",
    benefits: [
      "Queue management",
      "Parallel processing",
      "Resource optimization",
      "Scalable architecture"
    ]
  },
  {
    feature: "Authentication",
    icon: Key,
    description: "Secure API access with authentication",
    benefits: [
      "API key management",
      "Rate limiting",
      "Usage tracking",
      "Secure endpoints"
    ]
  }
];

const apiEndpoints = [
  {
    method: "POST",
    endpoint: "/api/v1/generate",
    description: "Generate images from text prompts",
    parameters: [
      { name: "prompt", type: "string", required: true, description: "Text description of the image" },
      { name: "negative_prompt", type: "string", required: false, description: "What to avoid in the image" },
      { name: "width", type: "integer", required: false, description: "Image width (default: 1024)" },
      { name: "height", type: "integer", required: false, description: "Image height (default: 1024)" },
      { name: "steps", type: "integer", required: false, description: "Number of denoising steps (default: 50)" },
      { name: "guidance_scale", type: "float", required: false, description: "Prompt adherence (default: 7.5)" }
    ]
  },
  {
    method: "GET",
    endpoint: "/api/v1/models",
    description: "List available models",
    parameters: [
      { name: "category", type: "string", required: false, description: "Filter by model category" },
      { name: "limit", type: "integer", required: false, description: "Number of models to return" }
    ]
  },
  {
    method: "GET",
    endpoint: "/api/v1/jobs/{job_id}",
    description: "Get job status and results",
    parameters: [
      { name: "job_id", type: "string", required: true, description: "Unique job identifier" }
    ]
  },
  {
    method: "POST",
    endpoint: "/api/v1/batch",
    description: "Submit batch generation jobs",
    parameters: [
      { name: "jobs", type: "array", required: true, description: "Array of generation requests" },
      { name: "priority", type: "string", required: false, description: "Job priority (low, normal, high)" }
    ]
  }
];

const codeExamples = [
  {
    language: "Python",
    icon: Terminal,
    example: `import requests
import json

# API endpoint
url = "https://api.dreambeesart.com/v1/generate"

# Request headers
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
}

# Request payload
payload = {
    "prompt": "A beautiful sunset over mountains",
    "width": 1024,
    "height": 1024,
    "steps": 50,
    "guidance_scale": 7.5
}

# Make request
response = requests.post(url, headers=headers, json=payload)

# Handle response
if response.status_code == 200:
    result = response.json()
    print(f"Job ID: {result['job_id']}")
    print(f"Status: {result['status']}")
else:
    print(f"Error: {response.status_code} - {response.text}")`
  },
  {
    language: "JavaScript",
    icon: Code,
    example: `const generateImage = async (prompt) => {
  const response = await fetch('https://api.dreambeesart.com/v1/generate', {
    method: 'POST',
    headers: {
      'Authorization': 'Bearer YOUR_API_KEY',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      prompt: prompt,
      width: 1024,
      height: 1024,
      steps: 50,
      guidance_scale: 7.5
    })
  });

  if (!response.ok) {
    throw new Error(\`HTTP error! status: \${response.status}\`);
  }

  const result = await response.json();
  return result;
};

// Usage
generateImage("A beautiful sunset over mountains")
  .then(result => {
    console.log('Job ID:', result.job_id);
    console.log('Status:', result.status);
  })
  .catch(error => {
    console.error('Error:', error);
  });`
  },
  {
    language: "cURL",
    icon: Terminal,
    example: `curl -X POST "https://api.dreambeesart.com/v1/generate" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "prompt": "A beautiful sunset over mountains",
    "width": 1024,
    "height": 1024,
    "steps": 50,
    "guidance_scale": 7.5
  }'`
  }
];

const sdkLibraries = [
  {
    language: "Python",
    description: "Official Python SDK with async support",
    features: ["Async/await support", "Type hints", "Error handling", "Progress callbacks"],
    install: "pip install dreambeesart-python",
    documentation: "https://docs.dreambeesart.com/python"
  },
  {
    language: "JavaScript/Node.js",
    description: "Official JavaScript SDK for Node.js and browsers",
    features: ["Promise-based API", "Browser compatibility", "TypeScript support", "Streaming support"],
    install: "npm install dreambeesart-js",
    documentation: "https://docs.dreambeesart.com/javascript"
  },
  {
    language: "Go",
    description: "Official Go SDK for high-performance applications",
    features: ["Goroutine support", "Context handling", "Structured logging", "HTTP/2 support"],
    install: "go get github.com/dreambeesart/go-sdk",
    documentation: "https://docs.dreambeesart.com/go"
  }
];

const rateLimits = [
  {
    tier: "Free",
    requests: "100/month",
    concurrent: "1",
    features: ["Basic API access", "Standard support", "Community forum"]
  },
  {
    tier: "Pro",
    requests: "10,000/month",
    concurrent: "5",
    features: ["Priority processing", "Email support", "Advanced features"]
  },
  {
    tier: "Enterprise",
    requests: "Unlimited",
    concurrent: "Unlimited",
    features: ["Dedicated support", "Custom SLA", "On-premise deployment"]
  }
];

export default function ApiPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <div className="flex items-center mb-6">
              <Link href="/documentation">
                <Button variant="ghost" size="sm" className="mr-4">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Documentation
                </Button>
              </Link>
            </div>
            
            <div className="flex items-center mb-6">
              <div className="w-12 h-12 bg-gradient-to-r from-indigo-500 to-blue-500 rounded-xl flex items-center justify-center mr-4">
                <Code className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">API Integration</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Integrate DreamBeesArt with your applications
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-indigo-500 text-indigo-600">
                <Code className="w-3 h-3 mr-1" />
                REST API
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Zap className="w-3 h-3 mr-1" />
                Real-time
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Key className="w-3 h-3 mr-1" />
                Secure
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* API Features */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">API Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {apiFeatures.map((feature, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center mr-3">
                    <feature.icon className="w-5 h-5 text-indigo-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{feature.feature}</h3>
                </div>
                <p className="text-gray-600 mb-4">{feature.description}</p>
                <ul className="space-y-2">
                  {feature.benefits.map((benefit, benefitIndex) => (
                    <li key={benefitIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-indigo-500 mr-2 flex-shrink-0" />
                      {benefit}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* API Endpoints */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">API Endpoints</h2>
          <div className="space-y-6">
            {apiEndpoints.map((endpoint, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <Badge 
                    variant={endpoint.method === 'POST' ? 'default' : 'outline'}
                    className="mr-3"
                  >
                    {endpoint.method}
                  </Badge>
                  <code className="text-lg font-mono text-gray-900">{endpoint.endpoint}</code>
                </div>
                <p className="text-gray-600 mb-4">{endpoint.description}</p>
                <div className="space-y-2">
                  <h4 className="font-semibold text-gray-900">Parameters:</h4>
                  {endpoint.parameters.map((param, paramIndex) => (
                    <div key={paramIndex} className="flex items-start space-x-4 text-sm">
                      <div className="w-20 flex-shrink-0">
                        <code className="text-blue-600">{param.name}</code>
                        {param.required && <span className="text-red-500 ml-1">*</span>}
                      </div>
                      <div className="w-16 flex-shrink-0">
                        <span className="text-gray-500">{param.type}</span>
                      </div>
                      <div className="flex-1">
                        <span className="text-gray-600">{param.description}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Code Examples */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Code Examples</h2>
          <div className="space-y-6">
            {codeExamples.map((example, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-8 h-8 bg-gray-100 rounded-lg flex items-center justify-center mr-3">
                    <example.icon className="w-4 h-4 text-gray-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{example.language}</h3>
                </div>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                  <code>{example.example}</code>
                </pre>
              </div>
            ))}
          </div>
        </motion.div>

        {/* SDK Libraries */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Official SDKs</h2>
          <div className="space-y-6">
            {sdkLibraries.map((sdk, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{sdk.language}</h3>
                    <p className="text-gray-600">{sdk.description}</p>
                  </div>
                  <Badge variant="outline" className="text-xs">
                    {sdk.install}
                  </Badge>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Features:</h4>
                    <ul className="space-y-1">
                      {sdk.features.map((feature, featureIndex) => (
                        <li key={featureIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-3 h-3 text-indigo-500 mr-2 flex-shrink-0" />
                          {feature}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Documentation:</h4>
                    <a 
                      href={sdk.documentation}
                      className="text-indigo-600 hover:text-indigo-800 flex items-center"
                    >
                      <ExternalLink className="w-4 h-4 mr-1" />
                      View Docs
                    </a>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Rate Limits */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Rate Limits & Pricing</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {rateLimits.map((tier, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="text-center mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">{tier.tier}</h3>
                  <p className="text-2xl font-bold text-indigo-600">{tier.requests}</p>
                  <p className="text-sm text-gray-500">requests per month</p>
                </div>
                <div className="space-y-2 mb-6">
                  {tier.features.map((feature, featureIndex) => (
                    <div key={featureIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-indigo-500 mr-2 flex-shrink-0" />
                      {feature}
                    </div>
                  ))}
                </div>
                <Button 
                  variant={tier.tier === 'Pro' ? 'default' : 'outline'}
                  className="w-full"
                >
                  {tier.tier === 'Free' ? 'Get Started' : 'Upgrade'}
                </Button>
              </div>
            ))}
          </div>
        </motion.div>

        {/* API Documentation CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="text-center bg-gradient-to-r from-indigo-500 to-blue-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Get Started with the API</h2>
          <p className="text-xl mb-8 opacity-90">
            Start building amazing applications with DreamBeesArt's powerful API.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-indigo-600 hover:bg-gray-100"
            >
              <Key className="w-5 h-5 mr-2" />
              Get API Key
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-indigo-600"
            >
              <Book className="w-5 h-5 mr-2" />
              Full Documentation
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
