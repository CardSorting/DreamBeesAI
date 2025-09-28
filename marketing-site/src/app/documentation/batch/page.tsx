"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Layers, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Play,
  Pause,
  Download,
  Settings,
  Clock,
  Zap,
  Folder
} from "lucide-react";
import Link from "next/link";

const batchTypes = [
  {
    type: "Prompt Variations",
    icon: Play,
    description: "Generate multiple variations of the same prompt",
    useCase: "Perfect for exploring different interpretations of your idea",
    features: [
      "Multiple prompt variations",
      "Consistent style across images",
      "Easy comparison of results",
      "Automatic naming and organization"
    ]
  },
  {
    type: "Parameter Sweeps",
    icon: Settings,
    description: "Test different settings with the same prompt",
    useCase: "Find optimal settings for your specific use case",
    features: [
      "Vary steps, guidance scale, or other parameters",
      "Systematic testing approach",
      "Visual comparison of results",
      "Export parameter combinations"
    ]
  },
  {
    type: "Model Comparison",
    icon: Layers,
    description: "Compare different models with identical settings",
    useCase: "Evaluate which model works best for your style",
    features: [
      "Same prompt across multiple models",
      "Side-by-side comparison",
      "Performance metrics",
      "Quality assessment tools"
    ]
  },
  {
    type: "Style Transfer",
    icon: Zap,
    description: "Apply different styles to the same base prompt",
    useCase: "Explore artistic styles and find your preferred aesthetic",
    features: [
      "Multiple style presets",
      "Consistent subject matter",
      "Style mixing capabilities",
      "Artistic direction exploration"
    ]
  }
];

const batchWorkflow = [
  {
    step: 1,
    title: "Setup Batch Job",
    description: "Configure your batch generation parameters",
    icon: Settings,
    details: [
      "Choose batch type (variations, parameters, models, styles)",
      "Set number of images to generate",
      "Configure output settings and naming",
      "Set priority and resource allocation"
    ]
  },
  {
    step: 2,
    title: "Queue Management",
    description: "Monitor and manage your batch jobs",
    icon: Play,
    details: [
      "View active and pending jobs",
      "Adjust queue priority",
      "Pause or cancel jobs if needed",
      "Monitor resource usage and progress"
    ]
  },
  {
    step: 3,
    title: "Progress Tracking",
    description: "Track generation progress and performance",
    icon: Clock,
    details: [
      "Real-time progress indicators",
      "Estimated time remaining",
      "Performance metrics and statistics",
      "Error handling and retry logic"
    ]
  },
  {
    step: 4,
    title: "Results Organization",
    description: "Automatically organize and export results",
    icon: Folder,
    details: [
      "Automatic folder organization",
      "Metadata tagging and search",
      "Batch export options",
      "Quality filtering and selection"
    ]
  }
];

const batchTips = [
  {
    tip: "Start with small batches",
    description: "Test your settings with 5-10 images before running large batches",
    icon: CheckCircle
  },
  {
    tip: "Use consistent naming",
    description: "Set up clear naming conventions for easy organization",
    icon: CheckCircle
  },
  {
    tip: "Monitor system resources",
    description: "Large batches can use significant RAM and storage",
    icon: CheckCircle
  },
  {
    tip: "Save successful settings",
    description: "Create presets for batch configurations that work well",
    icon: CheckCircle
  }
];

const batchExamples = [
  {
    scenario: "Character Design Exploration",
    description: "Generate 20 variations of a character with different styles",
    settings: {
      batchSize: "20",
      variations: "Style, pose, clothing, expression",
      timeEstimate: "15-30 minutes"
    }
  },
  {
    scenario: "Parameter Optimization",
    description: "Test 5 different guidance scales to find the sweet spot",
    settings: {
      batchSize: "5",
      variations: "Guidance scale: 5, 7, 10, 12, 15",
      timeEstimate: "5-10 minutes"
    }
  },
  {
    scenario: "Model Comparison",
    description: "Compare 3 different models on the same prompt",
    settings: {
      batchSize: "3",
      variations: "Different AI models",
      timeEstimate: "10-20 minutes"
    }
  },
  {
    scenario: "Style Exploration",
    description: "Generate the same scene in 8 different artistic styles",
    settings: {
      batchSize: "8",
      variations: "Oil painting, watercolor, digital art, anime, etc.",
      timeEstimate: "20-40 minutes"
    }
  }
];

export default function BatchPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-orange-500 to-red-500 rounded-xl flex items-center justify-center mr-4">
                <Layers className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Batch Processing</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Generate multiple images efficiently with batch operations
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-orange-500 text-orange-600">
                <Layers className="w-3 h-3 mr-1" />
                Batch Processing
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Zap className="w-3 h-3 mr-1" />
                Efficient
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Settings className="w-3 h-3 mr-1" />
                Automated
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Batch Types */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Types of Batch Processing</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {batchTypes.map((type, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center mr-3">
                    <type.icon className="w-5 h-5 text-orange-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{type.type}</h3>
                </div>
                <p className="text-gray-600 mb-4">{type.description}</p>
                <div className="bg-blue-50 rounded-lg p-3 mb-4">
                  <p className="text-sm text-blue-700">
                    <strong>Best for:</strong> {type.useCase}
                  </p>
                </div>
                <ul className="space-y-2">
                  {type.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-orange-500 mr-2 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Batch Workflow */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Batch Processing Workflow</h2>
          <div className="space-y-8">
            {batchWorkflow.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-orange-500 to-red-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <step.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                    <p className="text-gray-600 mb-4">{step.description}</p>
                    <ul className="space-y-2">
                      {step.details.map((detail, detailIndex) => (
                        <li key={detailIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-orange-500 mr-2 flex-shrink-0" />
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

        {/* Batch Examples */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Common Batch Scenarios</h2>
          <div className="space-y-6">
            {batchExamples.map((example, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{example.scenario}</h3>
                    <p className="text-gray-600">{example.description}</p>
                  </div>
                  <Badge variant="outline" className="text-xs">
                    {example.settings.timeEstimate}
                  </Badge>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-orange-50 rounded-lg p-3">
                    <p className="text-sm text-orange-700">
                      <strong>Batch Size:</strong> {example.settings.batchSize}
                    </p>
                  </div>
                  <div className="bg-blue-50 rounded-lg p-3">
                    <p className="text-sm text-blue-700">
                      <strong>Variations:</strong> {example.settings.variations}
                    </p>
                  </div>
                  <div className="bg-green-50 rounded-lg p-3">
                    <p className="text-sm text-green-700">
                      <strong>Time:</strong> {example.settings.timeEstimate}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Batch Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Pro Tips for Batch Processing</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {batchTips.map((tip, index) => (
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

        {/* Batch Processing CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="text-center bg-gradient-to-r from-orange-500 to-red-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Start Batch Processing</h2>
          <p className="text-xl mb-8 opacity-90">
            Create multiple variations efficiently and explore different creative directions.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-orange-600 hover:bg-gray-100"
            >
              <Play className="w-5 h-5 mr-2" />
              Create Batch Job
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-orange-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              View Examples
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
