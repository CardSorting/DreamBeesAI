"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  BookOpen, 
  Download, 
  Code, 
  Zap, 
  Shield, 
  Users,
  ArrowRight,
  ExternalLink,
  FileText,
  Video,
  MessageSquare
} from "lucide-react";

const documentationSections = [
  {
    title: "Getting Started",
    description: "Learn the basics and get up and running quickly",
    icon: BookOpen,
    items: [
      { title: "Installation Guide", description: "Step-by-step installation instructions", href: "/documentation/installation" },
      { title: "Quick Start", description: "Create your first AI-generated image", href: "/documentation/quickstart" },
      { title: "System Requirements", description: "Hardware and software requirements", href: "/documentation/requirements" },
      { title: "Troubleshooting", description: "Common issues and solutions", href: "/documentation/troubleshooting" }
    ]
  },
  {
    title: "User Guide",
    description: "Comprehensive guides for all features",
    icon: FileText,
    items: [
      { title: "Interface Overview", description: "Understanding the user interface", href: "/documentation/interface" },
      { title: "Model Management", description: "Downloading and managing AI models", href: "/documentation/models" },
      { title: "Generation Settings", description: "Configuring generation parameters", href: "/documentation/settings" },
      { title: "Batch Processing", description: "Generating multiple images at once", href: "/documentation/batch" }
    ]
  },
  {
    title: "Advanced Features",
    description: "Power user features and customization",
    icon: Code,
    items: [
      { title: "Custom Models", description: "Using your own trained models", href: "/documentation/custom-models" },
      { title: "API Integration", description: "Integrating with external applications", href: "/documentation/api" },
      { title: "Scripting", description: "Automation and scripting capabilities", href: "/documentation/scripting" },
      { title: "Performance Tuning", description: "Optimizing for your hardware", href: "/documentation/performance" }
    ]
  },
  {
    title: "Video Tutorials",
    description: "Watch step-by-step video guides",
    icon: Video,
    items: [
      { title: "Getting Started Video", description: "Complete walkthrough for beginners", href: "/documentation/video-start" },
      { title: "Advanced Techniques", description: "Professional tips and tricks", href: "/documentation/video-advanced" },
      { title: "Model Training", description: "Training custom models", href: "/documentation/video-training" },
      { title: "Troubleshooting Videos", description: "Visual solutions to common problems", href: "/documentation/video-troubleshoot" }
    ]
  }
];

const quickLinks = [
  { title: "Download Latest Version", icon: Download, href: "#download" },
  { title: "API Documentation", icon: Code, href: "/documentation/api" },
  { title: "Discord Community", icon: Users, href: "https://discord.gg/HUszB2Sppd" },
  { title: "Report Bug", icon: MessageSquare, href: "#bug-report" }
];

export default function DocumentationPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center"
          >
            <div className="flex items-center justify-center mb-6">
              <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center mr-4">
                <BookOpen className="w-7 h-7 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900">Documentation</h1>
            </div>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-8">
              Everything you need to know about DreamBeesArt. From basic setup to advanced features, 
              our comprehensive documentation has you covered.
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Shield className="w-3 h-3 mr-1" />
                Always Up-to-Date
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Zap className="w-3 h-3 mr-1" />
                Lightning Fast
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Users className="w-3 h-3 mr-1" />
                Community Driven
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      {/* Quick Links */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Quick Links</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {quickLinks.map((link, index) => (
              <motion.a
                key={index}
                href={link.href}
                target={link.href.startsWith('http') ? '_blank' : undefined}
                rel={link.href.startsWith('http') ? 'noopener noreferrer' : undefined}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <div className="flex items-center mb-3">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <link.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <ExternalLink className="w-4 h-4 text-gray-400" />
                </div>
                <h3 className="font-semibold text-gray-900">{link.title}</h3>
              </motion.a>
            ))}
          </div>
        </motion.div>

        {/* Documentation Sections */}
        <div className="space-y-16">
          {documentationSections.map((section, sectionIndex) => (
            <motion.div
              key={sectionIndex}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 + sectionIndex * 0.1 }}
              className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100"
            >
              <div className="flex items-center mb-6">
                <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center mr-4">
                  <section.icon className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">{section.title}</h2>
                  <p className="text-gray-600">{section.description}</p>
                </div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {section.items.map((item, itemIndex) => (
                  <motion.a
                    key={itemIndex}
                    href={item.href}
                    whileHover={{ x: 5 }}
                    className="group flex items-center p-4 rounded-lg hover:bg-gray-50 transition-all duration-300"
                  >
                    <div className="flex-1">
                      <h3 className="font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
                        {item.title}
                      </h3>
                      <p className="text-gray-600 text-sm mt-1">{item.description}</p>
                    </div>
                    <ArrowRight className="w-5 h-5 text-gray-400 group-hover:text-blue-600 transition-colors" />
                  </motion.a>
                ))}
              </div>
            </motion.div>
          ))}
        </div>

        {/* Call to Action */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mt-16 text-center bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Need More Help?</h2>
          <p className="text-xl mb-8 opacity-90">
            Can&apos;t find what you&apos;re looking for? Our community and support team are here to help.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100"
            >
              <MessageSquare className="w-5 h-5 mr-2" />
              Join Community
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-blue-600"
            >
              <Users className="w-5 h-5 mr-2" />
              Contact Support
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
