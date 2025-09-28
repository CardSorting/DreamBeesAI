"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Zap, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Upload,
  Download,
  Settings,
  Brain,
  Code,
  Star,
  AlertCircle
} from "lucide-react";
import Link from "next/link";

const trainingMethods = [
  {
    method: "Dreambooth",
    icon: Brain,
    description: "Fine-tune existing models with your own images",
    difficulty: "Intermediate",
    timeRequired: "2-4 hours",
    requirements: [
      "20-50 high-quality images",
      "Consistent subject matter",
      "Good lighting and composition",
      "GPU with 8+ GB VRAM"
    ],
    bestFor: "Personal portraits, specific objects, unique styles"
  },
  {
    method: "LoRA Training",
    icon: Star,
    description: "Create lightweight adapters for specific styles or concepts",
    difficulty: "Advanced",
    timeRequired: "1-3 hours",
    requirements: [
      "50-200 training images",
      "Consistent style or subject",
      "High-quality source material",
      "GPU with 12+ GB VRAM"
    ],
    bestFor: "Artistic styles, character consistency, specific aesthetics"
  },
  {
    method: "Textual Inversion",
    icon: Code,
    description: "Learn new concepts through text embeddings",
    difficulty: "Beginner",
    timeRequired: "30-60 minutes",
    requirements: [
      "5-20 representative images",
      "Clear concept definition",
      "Minimal GPU requirements",
      "Basic understanding of prompts"
    ],
    bestFor: "Simple concepts, objects, basic styles"
  }
];

const trainingSteps = [
  {
    step: 1,
    title: "Data Preparation",
    description: "Collect and prepare your training images",
    icon: Upload,
    details: [
      "Gather 20-200 high-quality images",
      "Ensure consistent lighting and composition",
      "Remove duplicates and low-quality images",
      "Resize images to 512x512 or 1024x1024",
      "Create proper file naming convention"
    ]
  },
  {
    step: 2,
    title: "Training Configuration",
    description: "Set up training parameters and settings",
    icon: Settings,
    details: [
      "Choose training method (Dreambooth, LoRA, etc.)",
      "Set learning rate and training steps",
      "Configure batch size and gradient accumulation",
      "Set up regularization and loss functions",
      "Choose base model for fine-tuning"
    ]
  },
  {
    step: 3,
    title: "Training Process",
    description: "Run the training and monitor progress",
    icon: Brain,
    details: [
      "Start training with configured parameters",
      "Monitor loss curves and convergence",
      "Check sample outputs during training",
      "Adjust parameters if needed",
      "Stop training when optimal results achieved"
    ]
  },
  {
    step: 4,
    title: "Model Testing",
    description: "Test and validate your trained model",
    icon: CheckCircle,
    details: [
      "Generate test images with various prompts",
      "Compare results with original model",
      "Test edge cases and limitations",
      "Fine-tune parameters if necessary",
      "Document model capabilities and usage"
    ]
  }
];

const modelSharing = [
  {
    platform: "Hugging Face",
    icon: ExternalLink,
    description: "Share models with the global AI community",
    features: [
      "Free hosting and distribution",
      "Version control and updates",
      "Community ratings and reviews",
      "Integration with popular tools"
    ]
  },
  {
    platform: "Civitai",
    icon: Star,
    description: "Specialized platform for AI art models",
    features: [
      "Dedicated AI art community",
      "Advanced search and filtering",
      "Model previews and examples",
      "Creator monetization options"
    ]
  },
  {
    platform: "GitHub",
    icon: Code,
    description: "Version control and collaboration for developers",
    features: [
      "Git-based version control",
      "Collaborative development",
      "Issue tracking and documentation",
      "Integration with CI/CD pipelines"
    ]
  }
];

const bestPractices = [
  {
    practice: "Quality over Quantity",
    description: "Use fewer high-quality images rather than many mediocre ones",
    icon: CheckCircle
  },
  {
    practice: "Consistent Data",
    description: "Ensure your training images have consistent style, lighting, and composition",
    icon: CheckCircle
  },
  {
    practice: "Proper Captioning",
    description: "Use descriptive and consistent captions for your training images",
    icon: CheckCircle
  },
  {
    practice: "Regular Validation",
    description: "Test your model frequently during training to avoid overfitting",
    icon: CheckCircle
  }
];

const commonIssues = [
  {
    issue: "Overfitting",
    description: "Model memorizes training images instead of learning concepts",
    solution: "Reduce training steps, increase regularization, or add more diverse data"
  },
  {
    issue: "Poor Generalization",
    description: "Model works well on training data but poorly on new prompts",
    solution: "Increase dataset diversity, adjust learning rate, or use better base model"
  },
  {
    issue: "Training Instability",
    description: "Loss curves are erratic or training fails to converge",
    solution: "Lower learning rate, reduce batch size, or check data quality"
  },
  {
    issue: "Memory Issues",
    description: "Out of memory errors during training",
    solution: "Reduce batch size, use gradient checkpointing, or train on smaller images"
  }
];

export default function CustomModelsPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-indigo-500 rounded-xl flex items-center justify-center mr-4">
                <Zap className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Custom Models</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Training and using your own AI models
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Brain className="w-3 h-3 mr-1" />
                Advanced
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Zap className="w-3 h-3 mr-1" />
                Custom Training
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Star className="w-3 h-3 mr-1" />
                Personalization
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Training Methods */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Training Methods</h2>
          <div className="space-y-8">
            {trainingMethods.map((method, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-6">
                  <div className="flex items-center">
                    <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mr-4">
                      <method.icon className="w-6 h-6 text-purple-600" />
                    </div>
                    <div>
                      <h3 className="text-xl font-semibold text-gray-900">{method.method}</h3>
                      <p className="text-gray-600">{method.description}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <Badge variant="outline" className="mb-2">
                      {method.difficulty}
                    </Badge>
                    <p className="text-sm text-gray-500">{method.timeRequired}</p>
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-3">Requirements:</h4>
                    <ul className="space-y-2">
                      {method.requirements.map((req, reqIndex) => (
                        <li key={reqIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-purple-500 mr-2 flex-shrink-0" />
                          {req}
                        </li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-3">Best for:</h4>
                    <p className="text-gray-600">{method.bestFor}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Training Steps */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Training Process</h2>
          <div className="space-y-8">
            {trainingSteps.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-indigo-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <step.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                    <p className="text-gray-600 mb-4">{step.description}</p>
                    <ul className="space-y-2">
                      {step.details.map((detail, detailIndex) => (
                        <li key={detailIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-purple-500 mr-2 flex-shrink-0" />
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

        {/* Model Sharing */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Sharing Your Models</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {modelSharing.map((platform, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <platform.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{platform.platform}</h3>
                </div>
                <p className="text-gray-600 mb-4">{platform.description}</p>
                <ul className="space-y-2">
                  {platform.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-blue-500 mr-2 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Best Practices */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Best Practices</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {bestPractices.map((practice, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
                    <practice.icon className="w-5 h-5 text-green-600" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">{practice.practice}</h3>
                    <p className="text-gray-600">{practice.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Common Issues */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Common Issues & Solutions</h2>
          <div className="space-y-6">
            {commonIssues.map((issue, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
                    <AlertCircle className="w-5 h-5 text-orange-600" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">{issue.issue}</h3>
                    <p className="text-gray-600 mb-3">{issue.description}</p>
                    <div className="bg-blue-50 rounded-lg p-3">
                      <p className="text-sm text-blue-700">
                        <strong>Solution:</strong> {issue.solution}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Training Resources CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="text-center bg-gradient-to-r from-purple-500 to-indigo-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Start Training Your Model</h2>
          <p className="text-xl mb-8 opacity-90">
            Create personalized AI models tailored to your specific needs and artistic vision.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-purple-600 hover:bg-gray-100"
            >
              <Brain className="w-5 h-5 mr-2" />
              Start Training
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-purple-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Training Guide
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
