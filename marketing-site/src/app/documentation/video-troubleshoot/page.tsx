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
  Wrench,
  AlertCircle,
  Settings,
  Monitor,
  Zap,
  Download
} from "lucide-react";
import Link from "next/link";

const troubleshootingVideos = [
  {
    title: "Common Installation Issues",
    description: "Solutions to the most frequent installation problems",
    duration: "18:30",
    level: "Beginner",
    views: "89K",
    rating: 4.7,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Permission errors and solutions",
      "Missing dependencies",
      "Driver compatibility issues",
      "System requirement problems"
    ]
  },
  {
    title: "Performance Optimization",
    description: "Fix slow generation and improve system performance",
    duration: "22:15",
    level: "Intermediate",
    views: "76K",
    rating: 4.8,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "GPU acceleration setup",
      "Memory optimization techniques",
      "Driver updates and configuration",
      "System resource management"
    ]
  },
  {
    title: "Model Loading Problems",
    description: "Troubleshoot model download and loading issues",
    duration: "16:45",
    level: "Beginner",
    views: "64K",
    rating: 4.6,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Download failures and retry methods",
      "Model corruption and validation",
      "Storage space management",
      "Network connectivity issues"
    ]
  },
  {
    title: "Generation Quality Issues",
    description: "Fix poor image quality and generation problems",
    duration: "20:20",
    level: "Intermediate",
    views: "71K",
    rating: 4.9,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Blurry or distorted images",
      "Color and contrast problems",
      "Prompt interpretation issues",
      "Settings optimization"
    ]
  },
  {
    title: "System Crashes and Errors",
    description: "Diagnose and fix application crashes and errors",
    duration: "25:10",
    level: "Advanced",
    views: "58K",
    rating: 4.7,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Memory-related crashes",
      "GPU driver conflicts",
      "System stability issues",
      "Error log analysis"
    ]
  },
  {
    title: "Network and Connectivity",
    description: "Resolve internet and server connection problems",
    duration: "14:35",
    level: "Beginner",
    views: "42K",
    rating: 4.5,
    thumbnail: "/api/placeholder/400/225",
    topics: [
      "Firewall and proxy settings",
      "DNS resolution issues",
      "API connectivity problems",
      "Offline mode configuration"
    ]
  }
];

const commonIssues = [
  {
    category: "Installation Issues",
    icon: Download,
    issues: [
      {
        problem: "Installation fails with permission error",
        solution: "Run installer as administrator or with sudo",
        video: "Common Installation Issues",
        timeStamp: "3:45"
      },
      {
        problem: "Application won't start after installation",
        solution: "Check system requirements and update drivers",
        video: "Common Installation Issues",
        timeStamp: "8:20"
      }
    ]
  },
  {
    category: "Performance Issues",
    icon: Zap,
    issues: [
      {
        problem: "Very slow image generation",
        solution: "Enable GPU acceleration and optimize settings",
        video: "Performance Optimization",
        timeStamp: "5:15"
      },
      {
        problem: "Out of memory errors",
        solution: "Reduce batch size and enable memory optimization",
        video: "Performance Optimization",
        timeStamp: "12:30"
      }
    ]
  },
  {
    category: "Model Issues",
    icon: Settings,
    issues: [
      {
        problem: "Models won't download",
        solution: "Check internet connection and firewall settings",
        video: "Model Loading Problems",
        timeStamp: "2:10"
      },
      {
        problem: "Models load but generation fails",
        solution: "Verify model integrity and compatibility",
        video: "Model Loading Problems",
        timeStamp: "9:45"
      }
    ]
  },
  {
    category: "Quality Issues",
    icon: Monitor,
    issues: [
      {
        problem: "Generated images appear blurry",
        solution: "Increase steps and check model quality",
        video: "Generation Quality Issues",
        timeStamp: "4:20"
      },
      {
        problem: "Images don't match prompt",
        solution: "Improve prompt clarity and adjust guidance scale",
        video: "Generation Quality Issues",
        timeStamp: "11:15"
      }
    ]
  }
];

const diagnosticSteps = [
  {
    step: 1,
    title: "Check System Requirements",
    description: "Verify your system meets minimum specifications",
    icon: Monitor,
    video: "Common Installation Issues",
    timeStamp: "1:30"
  },
  {
    step: 2,
    title: "Update Drivers",
    description: "Ensure all drivers are up to date",
    icon: Settings,
    video: "Performance Optimization",
    timeStamp: "3:45"
  },
  {
    step: 3,
    title: "Check Application Logs",
    description: "Review error logs for specific issues",
    icon: AlertCircle,
    video: "System Crashes and Errors",
    timeStamp: "7:20"
  },
  {
    step: 4,
    title: "Test with Minimal Settings",
    description: "Try basic configuration to isolate issues",
    icon: Wrench,
    video: "Generation Quality Issues",
    timeStamp: "5:10"
  }
];

const supportResources = [
  {
    title: "Community Forum",
    description: "Get help from other users and share solutions",
    icon: Users,
    href: "#community"
  },
  {
    title: "Discord Support",
    description: "Real-time chat with community and developers",
    icon: ExternalLink,
    href: "https://discord.gg/HUszB2Sppd"
  },
  {
    title: "GitHub Issues",
    description: "Report bugs and track development progress",
    icon: ExternalLink,
    href: "#github"
  },
  {
    title: "Email Support",
    description: "Direct support for complex issues",
    icon: ExternalLink,
    href: "#email"
  }
];

const quickFixes = [
  {
    fix: "Restart the application",
    description: "Simple restart often resolves temporary issues",
    icon: CheckCircle
  },
  {
    fix: "Update graphics drivers",
    description: "Outdated drivers cause many performance issues",
    icon: CheckCircle
  },
  {
    fix: "Clear application cache",
    description: "Remove temporary files that may be corrupted",
    icon: CheckCircle
  },
  {
    fix: "Check available disk space",
    description: "Ensure sufficient space for models and generated images",
    icon: CheckCircle
  }
];

export default function VideoTroubleshootPage() {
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
                <Wrench className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Troubleshooting Videos</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Visual solutions to common problems
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-orange-500 text-orange-600">
                <Wrench className="w-3 h-3 mr-1" />
                Troubleshooting
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Play className="w-3 h-3 mr-1" />
                Video Solutions
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Step-by-Step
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
                <p className="text-lg">Common Installation Issues</p>
                <p className="text-sm opacity-60">18:30 • 89K views</p>
              </div>
            </div>
            
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Common Installation Issues</h2>
                <p className="text-gray-600">Solutions to the most frequent installation problems</p>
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
                <span className="text-sm text-gray-500">4.7</span>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-2 mb-6">
              <Badge variant="outline">Beginner</Badge>
              <Badge variant="outline">Installation</Badge>
              <Badge variant="outline">Troubleshooting</Badge>
              <Badge variant="outline">Solutions</Badge>
            </div>
            
            <Button size="lg" className="w-full">
              <Play className="w-5 h-5 mr-2" />
              Watch Troubleshooting Video
            </Button>
          </div>
        </motion.div>

        {/* Troubleshooting Videos Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Troubleshooting Video Library</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {troubleshootingVideos.map((video, index) => (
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
                    variant={video.level === 'Advanced' ? 'default' : 'outline'}
                    className={video.level === 'Advanced' ? 'bg-red-500' : ''}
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

        {/* Common Issues */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Common Issues & Solutions</h2>
          <div className="space-y-8">
            {commonIssues.map((category, categoryIndex) => (
              <div key={categoryIndex} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-center mb-6">
                  <div className="w-12 h-12 bg-orange-100 rounded-xl flex items-center justify-center mr-4">
                    <category.icon className="w-6 h-6 text-orange-600" />
                  </div>
                  <h3 className="text-2xl font-semibold text-gray-900">{category.category}</h3>
                </div>
                
                <div className="space-y-6">
                  {category.issues.map((issue, issueIndex) => (
                    <div key={issueIndex} className="border-l-4 border-orange-200 pl-6">
                      <h4 className="text-lg font-semibold text-gray-900 mb-2">{issue.problem}</h4>
                      <p className="text-gray-600 mb-3">{issue.solution}</p>
                      <div className="flex items-center space-x-4">
                        <Button variant="outline" size="sm">
                          <Play className="w-4 h-4 mr-2" />
                          Watch Solution
                        </Button>
                        <span className="text-sm text-gray-500">
                          {issue.video} • {issue.timeStamp}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Diagnostic Steps */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">System Diagnostic Steps</h2>
          <div className="space-y-8">
            {diagnosticSteps.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-orange-500 to-red-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <step.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                    <p className="text-gray-600 mb-4">{step.description}</p>
                    <div className="flex items-center space-x-4">
                      <Button variant="outline" size="sm">
                        <Play className="w-4 h-4 mr-2" />
                        Watch Tutorial
                      </Button>
                      <span className="text-sm text-gray-500">
                        {step.video} • {step.timeStamp}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Quick Fixes */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Quick Fixes</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {quickFixes.map((fix, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
                    <fix.icon className="w-5 h-5 text-green-600" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">{fix.fix}</h3>
                    <p className="text-gray-600">{fix.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Support Resources */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Need More Help?</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {supportResources.map((resource, index) => (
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

        {/* Troubleshooting CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.4 }}
          className="text-center bg-gradient-to-r from-orange-500 to-red-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Still Having Issues?</h2>
          <p className="text-xl mb-8 opacity-90">
            Our support team and community are here to help you get back to creating.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-orange-600 hover:bg-gray-100"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Join Discord
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-orange-600"
            >
              <Wrench className="w-5 h-5 mr-2" />
              Contact Support
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
