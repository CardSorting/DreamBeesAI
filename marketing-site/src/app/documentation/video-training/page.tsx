"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Play, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Video,
  Clock,
  Users,
  Star,
  Brain,
  Settings,
  Upload,
  Download,
  Zap
} from "lucide-react";
import Link from "next/link";

const trainingTutorials = [
  {
    title: "Dreambooth Training Complete Guide",
    description: "Step-by-step guide to training custom models with Dreambooth",
    duration: "45:30",
    level: "Advanced",
    views: "67K",
    rating: 4.8,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Data preparation and curation",
      "Training configuration setup",
      "Monitoring training progress",
      "Testing and validation"
    ]
  },
  {
    title: "LoRA Model Training",
    description: "Create lightweight model adapters for specific styles",
    duration: "38:15",
    level: "Advanced",
    views: "54K",
    rating: 4.7,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "LoRA architecture overview",
      "Training data requirements",
      "Hyperparameter tuning",
      "Model deployment and usage"
    ]
  },
  {
    title: "Textual Inversion Training",
    description: "Learn new concepts through text embeddings",
    duration: "28:45",
    level: "Intermediate",
    views: "43K",
    rating: 4.6,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Concept learning basics",
      "Training data preparation",
      "Embedding optimization",
      "Integration with prompts"
    ]
  },
  {
    title: "Custom Dataset Creation",
    description: "Build high-quality training datasets from scratch",
    duration: "35:20",
    level: "Intermediate",
    views: "61K",
    rating: 4.9,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Image collection strategies",
      "Quality control and filtering",
      "Data augmentation techniques",
      "Dataset organization and labeling"
    ]
  },
  {
    title: "Model Fine-tuning Techniques",
    description: "Advanced techniques for optimizing model performance",
    duration: "42:10",
    level: "Expert",
    views: "38K",
    rating: 4.8,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Learning rate scheduling",
      "Regularization methods",
      "Loss function optimization",
      "Overfitting prevention"
    ]
  },
  {
    title: "Training Troubleshooting",
    description: "Common issues and solutions in model training",
    duration: "31:25",
    level: "Advanced",
    views: "49K",
    rating: 4.7,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Training instability issues",
      "Memory optimization",
      "Convergence problems",
      "Quality assessment methods"
    ]
  }
];

const trainingMethods = [
  {
    method: "Dreambooth",
    icon: Brain,
    description: "Fine-tune existing models with your own images",
    difficulty: "Advanced",
    timeRequired: "2-4 hours",
    requirements: [
      "20-50 high-quality images",
      "Consistent subject matter",
      "GPU with 8+ GB VRAM",
      "Basic understanding of ML concepts"
    ],
    bestFor: "Personal portraits, specific objects, unique styles"
  },
  {
    method: "LoRA Training",
    icon: Settings,
    description: "Create lightweight adapters for specific styles",
    difficulty: "Advanced",
    timeRequired: "1-3 hours",
    requirements: [
      "50-200 training images",
      "Consistent style or subject",
      "GPU with 12+ GB VRAM",
      "Advanced ML knowledge"
    ],
    bestFor: "Artistic styles, character consistency, specific aesthetics"
  },
  {
    method: "Textual Inversion",
    icon: Upload,
    description: "Learn new concepts through text embeddings",
    difficulty: "Intermediate",
    timeRequired: "30-60 minutes",
    requirements: [
      "5-20 representative images",
      "Clear concept definition",
      "Minimal GPU requirements",
      "Basic prompt understanding"
    ],
    bestFor: "Simple concepts, objects, basic styles"
  }
];

const trainingWorkflow = [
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

const hardwareRequirements = [
  {
    tier: "Minimum",
    specs: "GTX 1060 6GB, 16GB RAM",
    trainingTime: "4-8 hours",
    suitableFor: "Textual Inversion, small LoRA models"
  },
  {
    tier: "Recommended",
    specs: "RTX 3080 10GB, 32GB RAM",
    trainingTime: "2-4 hours",
    suitableFor: "Dreambooth, medium LoRA models"
  },
  {
    tier: "Optimal",
    specs: "RTX 4090 24GB, 64GB RAM",
    trainingTime: "1-2 hours",
    suitableFor: "Large models, batch training"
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

const resources = [
  {
    title: "Training Dataset Templates",
    description: "Pre-made templates for common training scenarios",
    icon: Download,
    href: "#templates"
  },
  {
    title: "Training Scripts",
    description: "Ready-to-use training scripts and configurations",
    icon: Settings,
    href: "#scripts"
  },
  {
    title: "Model Sharing Platform",
    description: "Share your trained models with the community",
    icon: Upload,
    href: "#sharing"
  },
  {
    title: "Training Community",
    description: "Connect with other model trainers and share knowledge",
    icon: Users,
    href: "#community"
  }
];

export default function VideoTrainingPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl flex items-center justify-center mr-4">
                <Brain className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Model Training Video</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Training custom models with professional techniques
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-indigo-500 text-indigo-600">
                <Brain className="w-3 h-3 mr-1" />
                Model Training
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Play className="w-3 h-3 mr-1" />
                Advanced
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Professional
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Featured Video */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <div className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100">
            <div className="aspect-video bg-gray-900 rounded-xl mb-6 flex items-center justify-center">
              <div className="text-center text-white">
                <Play className="w-16 h-16 mx-auto mb-4 opacity-80" />
                <p className="text-lg">Dreambooth Training Complete Guide</p>
                <p className="text-sm opacity-60">45:30 • 67K views</p>
              </div>
            </div>
            
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Dreambooth Training Complete Guide</h2>
                <p className="text-gray-600">Step-by-step guide to training custom models with Dreambooth</p>
              </div>
              <div className="flex items-center space-x-2">
                <div className="flex items-center">
                  {[...Array(5)].map((_, i) => (
                    <Star
                      key={i}
                      className={`w-4 h-4 ${
                        i < 4 ? 'text-yellow-400 fill-current' : 'text-gray-300'
                      }`}
                    />
                  ))}
                </div>
                <span className="text-sm text-gray-500">4.8</span>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-2 mb-6">
              <Badge variant="outline">Advanced</Badge>
              <Badge variant="outline">Dreambooth</Badge>
              <Badge variant="outline">Training</Badge>
              <Badge variant="outline">Custom Models</Badge>
            </div>
            
            <Button size="lg" className="w-full">
              <Play className="w-5 h-5 mr-2" />
              Watch Training Tutorial
            </Button>
          </div>
        </motion.div>

        {/* Training Methods */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Training Methods</h2>
          <div className="space-y-8">
            {trainingMethods.map((method, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-6">
                  <div className="flex items-center">
                    <div className="w-12 h-12 bg-indigo-100 rounded-xl flex items-center justify-center mr-4">
                      <method.icon className="w-6 h-6 text-indigo-600" />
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
                          <CheckCircle className="w-4 h-4 text-indigo-500 mr-2 flex-shrink-0" />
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

        {/* Training Tutorials Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Training Video Tutorials</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {trainingTutorials.map((video, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="aspect-video bg-gray-900 rounded-lg mb-4 flex items-center justify-center">
                  <div className="text-center text-white">
                    <Play className="w-12 h-12 mx-auto mb-2 opacity-80" />
                    <p className="text-sm">{video.duration}</p>
                  </div>
                </div>
                
                <div className="flex items-center justify-between mb-2">
                  <h3 className="text-lg font-semibold text-gray-900">{video.title}</h3>
                  <Badge 
                    variant={video.level === 'Expert' ? 'default' : 'outline'}
                    className={video.level === 'Expert' ? 'bg-red-500' : ''}
                  >
                    {video.level}
                  </Badge>
                </div>
                
                <p className="text-gray-600 mb-4">{video.description}</p>
                
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-4 text-sm text-gray-500">
                    <span className="flex items-center">
                      <Clock className="w-4 h-4 mr-1" />
                      {video.duration}
                    </span>
                    <span className="flex items-center">
                      <Users className="w-4 h-4 mr-1" />
                      {video.views}
                    </span>
                  </div>
                  <div className="flex items-center space-x-1">
                    <Star className="w-4 h-4 text-yellow-400 fill-current" />
                    <span className="text-sm text-gray-500">{video.rating}</span>
                  </div>
                </div>
                
                <Button variant="outline" size="sm" className="w-full">
                  <Play className="w-4 h-4 mr-2" />
                  Watch Video
                </Button>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Training Workflow */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Training Workflow</h2>
          <div className="space-y-8">
            {trainingWorkflow.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <step.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                    <p className="text-gray-600 mb-4">{step.description}</p>
                    <ul className="space-y-2">
                      {step.details.map((detail, detailIndex) => (
                        <li key={detailIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-indigo-500 mr-2 flex-shrink-0" />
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

        {/* Hardware Requirements */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Hardware Requirements</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {hardwareRequirements.map((tier, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="text-center mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">{tier.tier}</h3>
                  <p className="text-sm text-gray-500">{tier.specs}</p>
                </div>
                <div className="space-y-3">
                  <div className="bg-gray-50 rounded-lg p-3">
                    <p className="text-sm text-gray-700">
                      <strong>Training Time:</strong> {tier.trainingTime}
                    </p>
                  </div>
                  <div className="bg-blue-50 rounded-lg p-3">
                    <p className="text-sm text-blue-700">
                      <strong>Suitable for:</strong> {tier.suitableFor}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Best Practices */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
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

        {/* Additional Resources */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Training Resources</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {resources.map((resource, index) => (
              <motion.a
                key={index}
                href={resource.href}
                target={resource.href.startsWith('http') ? '_blank' : undefined}
                rel={resource.href.startsWith('http') ? 'noopener noreferrer' : undefined}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center mr-3">
                    <resource.icon className="w-5 h-5 text-indigo-600" />
                  </div>
                  <ExternalLink className="w-4 h-4 text-gray-400" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{resource.title}</h3>
                <p className="text-gray-600">{resource.description}</p>
              </motion.a>
            ))}
          </div>
        </motion.div>

        {/* Training CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.6 }}
          className="text-center bg-gradient-to-r from-indigo-500 to-purple-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Start Training Your Models</h2>
          <p className="text-xl mb-8 opacity-90">
            Learn to create custom AI models tailored to your specific needs and artistic vision.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-indigo-600 hover:bg-gray-100"
            >
              <Brain className="w-5 h-5 mr-2" />
              Start Training Course
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-indigo-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Join Training Community
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
