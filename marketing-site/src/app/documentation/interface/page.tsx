"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Monitor, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Layout,
  Palette,
  Settings,
  Image,
  Play,
  Download,
  Folder,
  History
} from "lucide-react";
import Link from "next/link";

const interfaceSections = [
  {
    title: "Main Canvas",
    icon: Layout,
    description: "The central workspace where your images are generated and displayed",
    features: [
      "Real-time preview of generated images",
      "Zoom and pan controls for detailed viewing",
      "Image comparison tools",
      "Full-screen mode for immersive viewing"
    ]
  },
  {
    title: "Prompt Input",
    icon: Palette,
    description: "Where you describe the image you want to generate",
    features: [
      "Rich text editor with syntax highlighting",
      "Prompt suggestions and autocomplete",
      "Negative prompt support",
      "Prompt history and favorites"
    ]
  },
  {
    title: "Generation Controls",
    icon: Play,
    description: "Settings and controls for image generation",
    features: [
      "One-click generation button",
      "Batch generation options",
      "Progress indicators and ETA",
      "Generation queue management"
    ]
  },
  {
    title: "Model Selector",
    icon: Image,
    description: "Choose and manage AI models for generation",
    features: [
      "Visual model browser with previews",
      "Model performance indicators",
      "Quick model switching",
      "Custom model upload support"
    ]
  },
  {
    title: "Settings Panel",
    icon: Settings,
    description: "Advanced configuration and preferences",
    features: [
      "Generation parameters (steps, guidance, etc.)",
      "Output format and quality settings",
      "Hardware acceleration options",
      "User preferences and themes"
    ]
  },
  {
    title: "Gallery & History",
    icon: History,
    description: "Access your generated images and generation history",
    features: [
      "Chronological generation history",
      "Organized gallery with tags",
      "Search and filter capabilities",
      "Export and sharing options"
    ]
  }
];

const navigationTips = [
  {
    tip: "Use keyboard shortcuts",
    description: "Press Ctrl+G (Cmd+G on Mac) to quickly generate images",
    icon: CheckCircle
  },
  {
    tip: "Right-click for context menus",
    description: "Right-click on images for quick actions like save, share, or delete",
    icon: CheckCircle
  },
  {
    tip: "Drag and drop models",
    description: "Drag model files directly into the interface to install them",
    icon: CheckCircle
  },
  {
    tip: "Use the sidebar",
    description: "Collapse the sidebar for more canvas space when needed",
    icon: CheckCircle
  }
];

const customizationOptions = [
  {
    category: "Layout",
    options: [
      "Adjustable panel sizes",
      "Collapsible sidebars",
      "Customizable toolbar",
      "Multiple workspace layouts"
    ]
  },
  {
    category: "Appearance",
    options: [
      "Dark and light themes",
      "Custom color schemes",
      "Font size adjustments",
      "High contrast mode"
    ]
  },
  {
    category: "Workflow",
    options: [
      "Custom keyboard shortcuts",
      "Auto-save preferences",
      "Default generation settings",
      "Quick action buttons"
    ]
  }
];

export default function InterfacePage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center mr-4">
                <Monitor className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Interface Overview</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Understanding the DreamBeesArt user interface
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Layout className="w-3 h-3 mr-1" />
                User Interface
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Beginner Friendly
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Settings className="w-3 h-3 mr-1" />
                Customizable
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Interface Sections */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Interface Components</h2>
          <div className="space-y-8">
            {interfaceSections.map((section, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-pink-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <section.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{section.title}</h3>
                    <p className="text-gray-600 mb-4">{section.description}</p>
                    <ul className="space-y-2">
                      {section.features.map((feature, featureIndex) => (
                        <li key={featureIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-purple-500 mr-2 flex-shrink-0" />
                          {feature}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Navigation Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Navigation Tips</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {navigationTips.map((tip, index) => (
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

        {/* Customization Options */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Customization Options</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {customizationOptions.map((category, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">{category.category}</h3>
                <ul className="space-y-2">
                  {category.options.map((option, optionIndex) => (
                    <li key={optionIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                      {option}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Interface Tour CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="text-center bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Take an Interactive Tour</h2>
          <p className="text-xl mb-8 opacity-90">
            Get hands-on experience with the interface through our interactive tutorial.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-purple-600 hover:bg-gray-100"
            >
              <Play className="w-5 h-5 mr-2" />
              Start Tour
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-purple-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Watch Demo
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
