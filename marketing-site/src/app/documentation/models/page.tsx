"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Image, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Download,
  Settings,
  Star,
  Zap,
  HardDrive,
  RefreshCw,
  Trash2
} from "lucide-react";
import Link from "next/link";

const modelTypes = [
  {
    type: "Stable Diffusion",
    icon: Image,
    description: "High-quality general-purpose models for various styles",
    features: [
      "Photorealistic images",
      "Artistic styles",
      "Character generation",
      "Landscape and architecture"
    ],
    size: "4-7 GB",
    recommended: true
  },
  {
    type: "LoRA Models",
    icon: Star,
    description: "Lightweight models for specific styles or characters",
    features: [
      "Character-specific training",
      "Art style adaptations",
      "Small file sizes",
      "Easy to combine"
    ],
    size: "10-200 MB",
    recommended: true
  },
  {
    type: "ControlNet",
    icon: Settings,
    description: "Advanced control over image composition and structure",
    features: [
      "Pose control",
      "Edge detection",
      "Depth mapping",
      "Composition control"
    ],
    size: "1-2 GB",
    recommended: false
  },
  {
    type: "Custom Models",
    icon: Zap,
    description: "User-trained models for specific use cases",
    features: [
      "Personalized training",
      "Domain-specific generation",
      "Unique artistic styles",
      "Specialized content"
    ],
    size: "Variable",
    recommended: false
  }
];

const modelManagement = [
  {
    action: "Download Models",
    icon: Download,
    description: "Get new models from the built-in model browser",
    steps: [
      "Open the Model Manager",
      "Browse available models",
      "Click download on desired models",
      "Wait for download to complete"
    ]
  },
  {
    action: "Update Models",
    icon: RefreshCw,
    description: "Keep your models up to date with latest versions",
    steps: [
      "Check for model updates",
      "Review changelog and improvements",
      "Download updated versions",
      "Replace old models if needed"
    ]
  },
  {
    action: "Organize Models",
    icon: Settings,
    description: "Organize your model collection for easy access",
    steps: [
      "Create custom categories",
      "Add tags and descriptions",
      "Set favorite models",
      "Arrange by usage frequency"
    ]
  },
  {
    action: "Remove Models",
    icon: Trash2,
    description: "Free up space by removing unused models",
    steps: [
      "Identify unused models",
      "Check disk space impact",
      "Remove models safely",
      "Clean up related files"
    ]
  }
];

const recommendedModels = [
  {
    name: "DreamShaper XL",
    type: "Stable Diffusion XL",
    description: "Excellent for photorealistic and artistic images",
    size: "6.6 GB",
    rating: 5,
    tags: ["photorealistic", "artistic", "versatile"]
  },
  {
    name: "Anime Diffusion",
    type: "Stable Diffusion",
    description: "Specialized for anime and manga style artwork",
    size: "4.2 GB",
    rating: 5,
    tags: ["anime", "manga", "character"]
  },
  {
    name: "Realistic Vision",
    type: "Stable Diffusion",
    description: "Ultra-realistic human portraits and scenes",
    size: "4.2 GB",
    rating: 4,
    tags: ["realistic", "portrait", "human"]
  },
  {
    name: "OpenJourney",
    type: "Stable Diffusion",
    description: "Midjourney-style artistic generations",
    size: "4.2 GB",
    rating: 4,
    tags: ["artistic", "midjourney", "creative"]
  }
];

const modelTips = [
  {
    tip: "Start with recommended models",
    description: "Begin with the most popular and well-tested models",
    icon: CheckCircle
  },
  {
    tip: "Check model compatibility",
    description: "Ensure models are compatible with your DreamBeesArt version",
    icon: CheckCircle
  },
  {
    tip: "Monitor disk space",
    description: "Models can take up significant storage space",
    icon: HardDrive
  },
  {
    tip: "Test before committing",
    description: "Try models with sample prompts before downloading large collections",
    icon: CheckCircle
  }
];

export default function ModelsPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-green-500 to-teal-500 rounded-xl flex items-center justify-center mr-4">
                <Image className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Model Management</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Downloading and managing AI models for image generation
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Image className="w-3 h-3 mr-1" />
                Model Library
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Download className="w-3 h-3 mr-1" />
                Easy Download
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Settings className="w-3 h-3 mr-1" />
                Organized
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Model Types */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Types of Models</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {modelTypes.map((model, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center">
                    <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-3">
                      <model.icon className="w-5 h-5 text-green-600" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">{model.type}</h3>
                      <p className="text-sm text-gray-500">{model.size}</p>
                    </div>
                  </div>
                  {model.recommended && (
                    <Badge variant="outline" className="border-green-500 text-green-600">
                      <Star className="w-3 h-3 mr-1" />
                      Recommended
                    </Badge>
                  )}
                </div>
                <p className="text-gray-600 mb-4">{model.description}</p>
                <ul className="space-y-2">
                  {model.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Model Management */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Model Management</h2>
          <div className="space-y-8">
            {modelManagement.map((action, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-green-500 to-teal-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <action.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{action.action}</h3>
                    <p className="text-gray-600 mb-4">{action.description}</p>
                    <ol className="space-y-2">
                      {action.steps.map((step, stepIndex) => (
                        <li key={stepIndex} className="flex items-start text-gray-600">
                          <span className="w-6 h-6 bg-green-100 text-green-600 rounded-full flex items-center justify-center text-sm font-semibold mr-3 flex-shrink-0 mt-0.5">
                            {stepIndex + 1}
                          </span>
                          {step}
                        </li>
                      ))}
                    </ol>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Recommended Models */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Recommended Models</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {recommendedModels.map((model, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{model.name}</h3>
                    <p className="text-sm text-gray-500">{model.type} • {model.size}</p>
                  </div>
                  <div className="flex items-center">
                    {[...Array(5)].map((_, i) => (
                      <Star
                        key={i}
                        className={`w-4 h-4 ${
                          i < model.rating ? 'text-yellow-400 fill-current' : 'text-gray-300'
                        }`}
                      />
                    ))}
                  </div>
                </div>
                <p className="text-gray-600 mb-4">{model.description}</p>
                <div className="flex flex-wrap gap-2">
                  {model.tags.map((tag, tagIndex) => (
                    <Badge key={tagIndex} variant="outline" className="text-xs">
                      {tag}
                    </Badge>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Model Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Pro Tips</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {modelTips.map((tip, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
                    <tip.icon className="w-5 h-5 text-blue-600" />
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

        {/* Model Browser CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="text-center bg-gradient-to-r from-green-500 to-teal-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Explore Model Library</h2>
          <p className="text-xl mb-8 opacity-90">
            Discover thousands of models and find the perfect one for your creative needs.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-green-600 hover:bg-gray-100"
            >
              <Download className="w-5 h-5 mr-2" />
              Browse Models
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-green-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Model Gallery
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
