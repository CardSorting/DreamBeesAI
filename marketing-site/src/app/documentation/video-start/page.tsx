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
  Download,
  BookOpen
} from "lucide-react";
import Link from "next/link";

const videoTutorials = [
  {
    title: "Getting Started with DreamBeesArt",
    description: "Complete beginner's guide to installing and using DreamBeesArt",
    duration: "15:30",
    level: "Beginner",
    views: "125K",
    rating: 4.8,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Installation and setup",
      "First image generation",
      "Understanding the interface",
      "Basic settings and options"
    ]
  },
  {
    title: "Creating Your First AI Artwork",
    description: "Step-by-step tutorial on generating your first amazing image",
    duration: "12:45",
    level: "Beginner",
    views: "98K",
    rating: 4.9,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Writing effective prompts",
      "Choosing the right model",
      "Adjusting generation settings",
      "Saving and organizing images"
    ]
  },
  {
    title: "Understanding Prompts and Keywords",
    description: "Master the art of writing prompts that get amazing results",
    duration: "18:20",
    level: "Beginner",
    views: "156K",
    rating: 4.7,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Prompt structure and syntax",
      "Style keywords and modifiers",
      "Quality and detail keywords",
      "Negative prompts and what to avoid"
    ]
  },
  {
    title: "Model Selection and Management",
    description: "Learn how to choose and manage different AI models",
    duration: "14:15",
    level: "Beginner",
    views: "87K",
    rating: 4.6,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Different types of models",
      "Downloading and installing models",
      "Model comparison and selection",
      "Organizing your model library"
    ]
  }
];

const learningPath = [
  {
    step: 1,
    title: "Installation & Setup",
    description: "Get DreamBeesArt installed and configured",
    video: "Getting Started with DreamBeesArt",
    duration: "15:30",
    completed: false
  },
  {
    step: 2,
    title: "First Generation",
    description: "Create your very first AI-generated image",
    video: "Creating Your First AI Artwork",
    duration: "12:45",
    completed: false
  },
  {
    step: 3,
    title: "Prompt Mastery",
    description: "Learn to write effective prompts",
    video: "Understanding Prompts and Keywords",
    duration: "18:20",
    completed: false
  },
  {
    step: 4,
    title: "Model Management",
    description: "Choose and manage different models",
    video: "Model Selection and Management",
    duration: "14:15",
    completed: false
  }
];

const quickTips = [
  {
    tip: "Start with simple prompts",
    description: "Begin with basic descriptions and gradually add complexity",
    icon: CheckCircle
  },
  {
    tip: "Use quality keywords",
    description: "Add words like 'high quality', 'detailed', 'professional' to improve results",
    icon: CheckCircle
  },
  {
    tip: "Experiment with different models",
    description: "Try various models to find the style that works best for you",
    icon: CheckCircle
  },
  {
    tip: "Save your favorite settings",
    description: "Create presets for settings that work well for your style",
    icon: CheckCircle
  }
];

const resources = [
  {
    title: "Prompt Library",
    description: "Collection of proven prompts for different styles",
    icon: BookOpen,
    href: "#prompt-library"
  },
  {
    title: "Model Gallery",
    description: "Browse and download recommended models",
    icon: Download,
    href: "#model-gallery"
  },
  {
    title: "Community Forum",
    description: "Connect with other users and share your creations",
    icon: Users,
    href: "#community"
  },
  {
    title: "Discord Server",
    description: "Real-time chat and support from the community",
    icon: ExternalLink,
    href: "https://discord.gg/HUszB2Sppd"
  }
];

export default function VideoStartPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-red-500 to-pink-500 rounded-xl flex items-center justify-center mr-4">
                <Play className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Getting Started Video</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Complete walkthrough for beginners
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-red-500 text-red-600">
                <Play className="w-3 h-3 mr-1" />
                Video Tutorial
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Beginner Friendly
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Clock className="w-3 h-3 mr-1" />
                15 min tutorial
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
                <p className="text-lg">Getting Started with DreamBeesArt</p>
                <p className="text-sm opacity-60">15:30 • 125K views</p>
              </div>
            </div>
            
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Getting Started with DreamBeesArt</h2>
                <p className="text-gray-600">Complete beginner&apos;s guide to installing and using DreamBeesArt</p>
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
              <Badge variant="outline">Beginner</Badge>
              <Badge variant="outline">Installation</Badge>
              <Badge variant="outline">Setup</Badge>
              <Badge variant="outline">First Steps</Badge>
            </div>
            
            <Button size="lg" className="w-full">
              <Play className="w-5 h-5 mr-2" />
              Watch Tutorial
            </Button>
          </div>
        </motion.div>

        {/* Learning Path */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Learning Path</h2>
          <div className="space-y-6">
            {learningPath.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center">
                  <div className="w-12 h-12 bg-gradient-to-r from-red-500 to-pink-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <span className="text-white font-bold text-lg">{step.step}</span>
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900">{step.title}</h3>
                    <p className="text-gray-600 mb-2">{step.description}</p>
                    <div className="flex items-center space-x-4 text-sm text-gray-500">
                      <span className="flex items-center">
                        <Video className="w-4 h-4 mr-1" />
                        {step.video}
                      </span>
                      <span className="flex items-center">
                        <Clock className="w-4 h-4 mr-1" />
                        {step.duration}
                      </span>
                    </div>
                  </div>
                  <Button variant="outline" size="sm">
                    <Play className="w-4 h-4 mr-2" />
                    Watch
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Video Tutorials Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">More Getting Started Videos</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {videoTutorials.slice(1).map((video, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="aspect-video bg-gray-900 rounded-lg mb-4 flex items-center justify-center">
                  <div className="text-center text-white">
                    <Play className="w-12 h-12 mx-auto mb-2 opacity-80" />
                    <p className="text-sm">{video.duration}</p>
                  </div>
                </div>
                
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{video.title}</h3>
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

        {/* Quick Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Quick Tips for Beginners</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {quickTips.map((tip, index) => (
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
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Additional Resources</h2>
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
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <resource.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <ExternalLink className="w-4 h-4 text-gray-400" />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{resource.title}</h3>
                <p className="text-gray-600">{resource.description}</p>
              </motion.a>
            ))}
          </div>
        </motion.div>

        {/* Start Learning CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="text-center bg-gradient-to-r from-red-500 to-pink-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Ready to Start Learning?</h2>
          <p className="text-xl mb-8 opacity-90">
            Follow our step-by-step video tutorials and become an AI art expert.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-red-600 hover:bg-gray-100"
            >
              <Play className="w-5 h-5 mr-2" />
              Start Learning
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-red-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              View All Videos
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
