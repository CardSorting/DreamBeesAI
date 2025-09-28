"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Zap, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Image,
  Settings,
  Play,
  Download,
  Wand2
} from "lucide-react";
import Link from "next/link";

const quickStartSteps = [
  {
    step: 1,
    title: "Launch DreamBeesArt",
    description: "Open the application and wait for it to initialize",
    icon: Play,
    details: [
      "Double-click the DreamBeesArt icon",
      "Wait for the application to load",
      "Ensure all models are properly loaded"
    ]
  },
  {
    step: 2,
    title: "Enter Your Prompt",
    description: "Describe the image you want to generate",
    icon: Wand2,
    details: [
      "Type your description in the prompt box",
      "Be specific about style, colors, and composition",
      "Use keywords like 'photorealistic', 'anime style', etc."
    ]
  },
  {
    step: 3,
    title: "Adjust Settings",
    description: "Fine-tune generation parameters",
    icon: Settings,
    details: [
      "Set image dimensions (512x512, 1024x1024, etc.)",
      "Choose number of steps (20-50 recommended)",
      "Select guidance scale (7-12 for most cases)"
    ]
  },
  {
    step: 4,
    title: "Generate & Download",
    description: "Create your image and save it",
    icon: Download,
    details: [
      "Click the 'Generate' button",
      "Wait for processing to complete",
      "Download or save your generated image"
    ]
  }
];

const examplePrompts = [
  {
    category: "Portrait",
    prompt: "A photorealistic portrait of a young woman with flowing red hair, soft lighting, professional photography",
    result: "High-quality portrait with realistic details"
  },
  {
    category: "Landscape",
    prompt: "A serene mountain landscape at sunset, golden hour lighting, misty valleys, cinematic composition",
    result: "Breathtaking landscape with atmospheric effects"
  },
  {
    category: "Fantasy",
    prompt: "A magical forest with glowing mushrooms, ethereal lighting, fantasy art style, detailed",
    result: "Imaginative fantasy scene with magical elements"
  },
  {
    category: "Abstract",
    prompt: "Abstract geometric patterns in blue and gold, modern art style, clean lines, minimalist",
    result: "Striking abstract composition with bold colors"
  }
];

const tipsAndTricks = [
  {
    tip: "Use specific art styles",
    description: "Mention styles like 'oil painting', 'watercolor', 'digital art', or 'photorealistic' for better results",
    icon: CheckCircle
  },
  {
    tip: "Include lighting details",
    description: "Specify lighting like 'golden hour', 'studio lighting', or 'dramatic shadows' for better atmosphere",
    icon: CheckCircle
  },
  {
    tip: "Add quality keywords",
    description: "Use terms like 'high quality', 'detailed', '4K', or 'professional' to improve output quality",
    icon: CheckCircle
  },
  {
    tip: "Experiment with negative prompts",
    description: "Use negative prompts to avoid unwanted elements like 'blurry', 'low quality', 'distorted'",
    icon: CheckCircle
  }
];

export default function QuickStartPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl flex items-center justify-center mr-4">
                <Zap className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Quick Start Guide</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Create your first AI-generated image in minutes
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-yellow-500 text-yellow-600">
                <Zap className="w-3 h-3 mr-1" />
                Quick Setup
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Beginner Friendly
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Image className="w-3 h-3 mr-1" />
                5 min tutorial
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Quick Start Steps */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">4 Simple Steps to Your First Image</h2>
          <div className="space-y-8">
            {quickStartSteps.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <step.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                    <p className="text-gray-600 mb-4">{step.description}</p>
                    <ul className="space-y-2">
                      {step.details.map((detail, detailIndex) => (
                        <li key={detailIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                          {detail}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Example Prompts */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Example Prompts to Try</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {examplePrompts.map((example, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <Image className="w-4 h-4 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{example.category}</h3>
                </div>
                <div className="mb-4">
                  <p className="text-sm text-gray-500 mb-2">Prompt:</p>
                  <p className="text-gray-700 italic">&quot;{example.prompt}&quot;</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500 mb-2">Expected Result:</p>
                  <p className="text-gray-600">{example.result}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Tips and Tricks */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Pro Tips for Better Results</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {tipsAndTricks.map((tip, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
                    <tip.icon className="w-5 h-5 text-green-600" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">{tip.tip}</h3>
                    <p className="text-gray-600">{tip.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Next Steps */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="text-center bg-gradient-to-r from-yellow-500 to-orange-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Ready to Create?</h2>
          <p className="text-xl mb-8 opacity-90">
            You&apos;re all set! Start generating amazing images with DreamBeesArt.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-orange-600 hover:bg-gray-100"
            >
              <Play className="w-5 h-5 mr-2" />
              Start Creating
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-orange-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              View User Guide
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
