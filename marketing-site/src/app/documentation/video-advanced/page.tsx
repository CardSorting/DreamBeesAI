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
  Zap,
  Settings,
  Palette,
  Code
} from "lucide-react";
import Link from "next/link";

const advancedTutorials = [
  {
    title: "Advanced Prompt Engineering",
    description: "Master complex prompt techniques for professional results",
    duration: "25:45",
    level: "Advanced",
    views: "89K",
    rating: 4.9,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Weighted prompts and emphasis",
      "Style transfer techniques",
      "Composition and framing",
      "Advanced negative prompts"
    ]
  },
  {
    title: "Custom Model Training",
    description: "Train your own AI models with Dreambooth and LoRA",
    duration: "42:30",
    level: "Expert",
    views: "67K",
    rating: 4.8,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Data preparation and curation",
      "Dreambooth training process",
      "LoRA model creation",
      "Model testing and optimization"
    ]
  },
  {
    title: "API Integration & Automation",
    description: "Integrate DreamBeesArt into your applications and workflows",
    duration: "35:20",
    level: "Advanced",
    views: "54K",
    rating: 4.7,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "REST API usage",
      "Python SDK integration",
      "Batch processing automation",
      "Webhook implementation"
    ]
  },
  {
    title: "Performance Optimization",
    description: "Maximize generation speed and quality on your hardware",
    duration: "28:15",
    level: "Advanced",
    views: "73K",
    rating: 4.6,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "GPU optimization techniques",
      "Memory management strategies",
      "Hardware-specific tuning",
      "Benchmarking and monitoring"
    ]
  },
  {
    title: "Advanced Post-Processing",
    description: "Professional image editing and enhancement techniques",
    duration: "31:40",
    level: "Advanced",
    views: "61K",
    rating: 4.8,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Upscaling and enhancement",
      "Color correction and grading",
      "Compositing and blending",
      "Export optimization"
    ]
  },
  {
    title: "Workflow Automation",
    description: "Create automated pipelines for content generation",
    duration: "38:50",
    level: "Expert",
    views: "45K",
    rating: 4.9,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Scripting and automation",
      "Batch processing workflows",
      "Integration with external tools",
      "Deployment and scaling"
    ]
  }
];

const skillLevels = [
  {
    level: "Intermediate",
    icon: Settings,
    description: "For users comfortable with basics",
    requirements: [
      "Basic understanding of AI art generation",
      "Familiarity with prompt writing",
      "Experience with different models",
      "Basic image editing knowledge"
    ]
  },
  {
    level: "Advanced",
    icon: Zap,
    description: "For power users and professionals",
    requirements: [
      "Strong prompt engineering skills",
      "Understanding of model training",
      "Programming knowledge helpful",
      "Professional image editing experience"
    ]
  },
  {
    level: "Expert",
    icon: Code,
    description: "For developers and technical users",
    requirements: [
      "Advanced programming skills",
      "Deep understanding of AI/ML",
      "System administration knowledge",
      "Custom development experience"
    ]
  }
];

const advancedTechniques = [
  {
    technique: "Prompt Weighting",
    description: "Use parentheses and brackets to control emphasis",
    example: "(beautiful landscape:1.3), [detailed], (high quality:1.2)",
    icon: Palette
  },
  {
    technique: "Style Transfer",
    description: "Combine multiple artistic styles in one image",
    example: "photorealistic portrait in the style of van gogh, oil painting",
    icon: Palette
  },
  {
    technique: "Composition Control",
    description: "Control camera angles, lighting, and framing",
    example: "wide shot, dramatic lighting, rule of thirds, cinematic",
    icon: Settings
  },
  {
    technique: "Negative Prompting",
    description: "Exclude unwanted elements from generation",
    example: "negative: blurry, low quality, distorted, watermark",
    icon: Settings
  }
];

const proTips = [
  {
    tip: "Use reference images",
    description: "Upload reference images to guide generation style and composition",
    icon: CheckCircle
  },
  {
    tip: "Experiment with samplers",
    description: "Different samplers produce different artistic styles and speeds",
    icon: CheckCircle
  },
  {
    tip: "Layer multiple models",
    description: "Combine base models with LoRA adapters for unique results",
    icon: CheckCircle
  },
  {
    tip: "Master the art of iteration",
    description: "Use img2img and inpainting to refine and perfect your images",
    icon: CheckCircle
  }
];

const resources = [
  {
    title: "Advanced Prompt Library",
    description: "Collection of complex, professional prompts",
    icon: Palette,
    href: "#advanced-prompts"
  },
  {
    title: "Model Training Guide",
    description: "Comprehensive guide to training custom models",
    icon: Settings,
    href: "#training-guide"
  },
  {
    title: "API Documentation",
    description: "Complete API reference and examples",
    icon: Code,
    href: "#api-docs"
  },
  {
    title: "Community Showcase",
    description: "See what advanced users are creating",
    icon: ExternalLink,
    href: "#showcase"
  }
];

export default function VideoAdvancedPage() {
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
                <h1 className="text-4xl font-bold text-gray-900">Advanced Techniques Video</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Professional tips and tricks for power users
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Zap className="w-3 h-3 mr-1" />
                Advanced
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Play className="w-3 h-3 mr-1" />
                Professional
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Expert Level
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
                <p className="text-lg">Advanced Prompt Engineering</p>
                <p className="text-sm opacity-60">25:45 • 89K views</p>
              </div>
            </div>
            
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Advanced Prompt Engineering</h2>
                <p className="text-gray-600">Master complex prompt techniques for professional results</p>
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
                <span className="text-sm text-gray-500">4.9</span>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-2 mb-6">
              <Badge variant="outline">Advanced</Badge>
              <Badge variant="outline">Prompt Engineering</Badge>
              <Badge variant="outline">Professional</Badge>
              <Badge variant="outline">Techniques</Badge>
            </div>
            
            <Button size="lg" className="w-full">
              <Play className="w-5 h-5 mr-2" />
              Watch Advanced Tutorial
            </Button>
          </div>
        </motion.div>

        {/* Skill Levels */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Skill Levels</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {skillLevels.map((level, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center mr-3">
                    <level.icon className="w-5 h-5 text-purple-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{level.level}</h3>
                </div>
                <p className="text-gray-600 mb-4">{level.description}</p>
                <ul className="space-y-2">
                  {level.requirements.map((req, reqIndex) => (
                    <li key={reqIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-purple-500 mr-2 flex-shrink-0" />
                      {req}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Advanced Tutorials Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Advanced Video Tutorials</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {advancedTutorials.map((video, index) => (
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

        {/* Advanced Techniques */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Advanced Techniques</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {advancedTechniques.map((technique, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <technique.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{technique.technique}</h3>
                </div>
                <p className="text-gray-600 mb-4">{technique.description}</p>
                <div className="bg-gray-50 rounded-lg p-3">
                  <p className="text-sm text-gray-700 font-mono">{technique.example}</p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Pro Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Pro Tips</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {proTips.map((tip, index) => (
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

        {/* Additional Resources */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Advanced Resources</h2>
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
                  <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center mr-3">
                    <resource.icon className="w-5 h-5 text-purple-600" />
                  </div>
                  <ExternalLink className="w-4 h-4 text-gray-400" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{resource.title}</h3>
                <p className="text-gray-600">{resource.description}</p>
              </motion.a>
            ))}
          </div>
        </motion.div>

        {/* Advanced Learning CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.4 }}
          className="text-center bg-gradient-to-r from-purple-500 to-indigo-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Master Advanced Techniques</h2>
          <p className="text-xl mb-8 opacity-90">
            Take your AI art skills to the next level with professional techniques and workflows.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-purple-600 hover:bg-gray-100"
            >
              <Zap className="w-5 h-5 mr-2" />
              Start Advanced Course
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-purple-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Join Pro Community
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
