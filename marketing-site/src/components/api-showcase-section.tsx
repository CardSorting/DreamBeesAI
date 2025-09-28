"use client";

import { motion } from "framer-motion";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { 
  Code, 
  Copy, 
  Check, 
  Terminal, 
  Globe, 
  Zap,
  Shield,
  ArrowRight,
  ExternalLink
} from "lucide-react";
import { useState } from "react";

const apiExamples = [
  {
    title: "cURL",
    language: "bash",
    code: `curl -X POST "http://localhost:8000/v1/images/generations" \\
  -H "Content-Type: application/json" \\
  -d '{
    "model": "dreambeesart-sdxl-1.0",
    "prompt": "A majestic dragon flying over a medieval castle",
    "n": 1,
    "size": "1024x1024",
    "quality": "standard"
  }'`,
    description: "Simple HTTP request to generate an image"
  },
  {
    title: "Python",
    language: "python",
    code: `import requests

response = requests.post(
    'http://localhost:8000/v1/images/generations',
    headers={'Content-Type': 'application/json'},
    json={
        'model': 'dreambeesart-sdxl-1.0',
        'prompt': 'A beautiful sunset over mountains',
        'n': 1,
        'size': '1024x1024'
    }
)

data = response.json()
print(data['data'][0]['url'])`,
    description: "Python integration example"
  },
  {
    title: "JavaScript",
    language: "javascript",
    code: `const response = await fetch('http://localhost:8000/v1/images/generations', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: 'dreambeesart-sdxl-1.0',
    prompt: 'A futuristic cityscape at night',
    n: 1,
    size: '1024x1024'
  })
});

const data = await response.json();
console.log(data.data[0].url);`,
    description: "JavaScript/Node.js integration"
  }
];

const apiFeatures = [
  {
    icon: Globe,
    title: "OpenAI Compatible",
    description: "Drop-in replacement for DALL-E API. Use existing OpenAI client libraries with minimal changes.",
    color: "text-blue-500"
  },
  {
    icon: Zap,
    title: "Real-time Streaming",
    description: "Get live progress updates during image generation with streaming responses.",
    color: "text-yellow-500"
  },
  {
    icon: Shield,
    title: "Rate Limited",
    description: "Built-in rate limiting and session management for production-ready applications.",
    color: "text-green-500"
  },
  {
    icon: Terminal,
    title: "RESTful API",
    description: "Standard HTTP methods with comprehensive error handling and status codes.",
    color: "text-purple-500"
  }
];

export default function ApiShowcaseSection() {
  const [copiedCode, setCopiedCode] = useState<string | null>(null);

  const copyToClipboard = async (code: string, id: string) => {
    try {
      await navigator.clipboard.writeText(code);
      setCopiedCode(id);
      setTimeout(() => setCopiedCode(null), 2000);
    } catch (error) {
      console.error('Failed to copy code:', error);
    }
  };

  return (
    <section className="py-24 bg-gradient-to-b from-slate-50 to-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <Badge variant="secondary" className="mb-4 px-4 py-2 text-sm font-medium">
            <Code className="w-4 h-4 mr-2" />
            Developer API
          </Badge>
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
            OpenAI-Compatible
            <span className="block bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              API Integration
            </span>
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Integrate DreamBeesArt into your applications with our fully compatible OpenAI API. 
            Use existing client libraries and workflows with local AI processing.
          </p>
        </motion.div>

        {/* API Features */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          viewport={{ once: true }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16"
        >
          {apiFeatures.map((feature, index) => (
            <Card key={index} className="text-center hover:shadow-lg transition-all duration-300">
              <CardHeader className="pb-4">
                <div className={`p-3 rounded-lg bg-gray-100 ${feature.color} mx-auto w-fit`}>
                  <feature.icon className="w-6 h-6" />
                </div>
                <CardTitle className="text-lg font-semibold text-gray-900">
                  {feature.title}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-gray-600">
                  {feature.description}
                </CardDescription>
              </CardContent>
            </Card>
          ))}
        </motion.div>

        {/* Code Examples */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          viewport={{ once: true }}
          className="mb-16"
        >
          <h3 className="text-2xl font-bold text-gray-900 text-center mb-8">
            Get Started in Minutes
          </h3>
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {apiExamples.map((example, index) => (
              <Card key={index} className="hover:shadow-lg transition-all duration-300">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-lg font-semibold text-gray-900">
                      {example.title}
                    </CardTitle>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => copyToClipboard(example.code, example.title)}
                      className="text-gray-500 hover:text-gray-700"
                    >
                      {copiedCode === example.title ? (
                        <Check className="w-4 h-4" />
                      ) : (
                        <Copy className="w-4 h-4" />
                      )}
                    </Button>
                  </div>
                  <CardDescription className="text-sm text-gray-600">
                    {example.description}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg text-sm overflow-x-auto">
                    <code className={`language-${example.language}`}>{example.code}</code>
                  </pre>
                </CardContent>
              </Card>
            ))}
          </div>
        </motion.div>

        {/* Response Example */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          viewport={{ once: true }}
          className="mb-16"
        >
          <h3 className="text-2xl font-bold text-gray-900 text-center mb-8">
            Response Format
          </h3>
          <Card className="max-w-4xl mx-auto">
            <CardHeader>
              <CardTitle className="text-lg font-semibold text-gray-900">
                Standard OpenAI-Compatible Response
              </CardTitle>
            </CardHeader>
            <CardContent>
              <pre className="bg-gray-900 text-gray-100 p-6 rounded-lg text-sm overflow-x-auto">
                <code>{`{
  "created": 1704067200,
  "data": [
    {
      "url": "http://localhost:8000/public/generated/image-123.png",
      "revised_prompt": "A majestic dragon flying over a medieval castle with enhanced details"
    }
  ],
  "usage": {
    "prompt_tokens": 8,
    "completion_tokens": 0,
    "total_tokens": 8
  }
}`}</code>
              </pre>
            </CardContent>
          </Card>
        </motion.div>

        {/* CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.8 }}
          viewport={{ once: true }}
          className="text-center"
        >
          <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl p-8 text-white">
            <h3 className="text-2xl font-bold mb-4">
              Ready to Integrate AI Image Generation?
            </h3>
            <p className="text-blue-100 mb-6 max-w-2xl mx-auto">
              Download DreamBeesArt and start using our API today. 
              Perfect for developers, startups, and enterprises building AI-powered applications.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
              <motion.div
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Button className="bg-white text-blue-600 px-8 py-3 rounded-full font-semibold hover:bg-gray-100 transition-colors">
                  <Code className="w-5 h-5 mr-2" />
                  View API Documentation
                  <ExternalLink className="w-4 h-4 ml-2" />
                </Button>
              </motion.div>
              <motion.div
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Button 
                  variant="outline" 
                  className="border-white text-white hover:bg-white hover:text-blue-600 px-8 py-3 rounded-full font-semibold transition-colors"
                >
                  <ArrowRight className="w-5 h-5 mr-2" />
                  Get Started Free
                </Button>
              </motion.div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
