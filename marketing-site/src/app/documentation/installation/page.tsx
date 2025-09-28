"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Download, 
  CheckCircle, 
  AlertCircle, 
  ArrowLeft,
  ExternalLink,
  Monitor,
  Cpu,
  HardDrive,
  MemoryStick
} from "lucide-react";
import Link from "next/link";

const systemRequirements = [
  {
    category: "Operating System",
    icon: Monitor,
    requirements: [
      "Windows 10/11 (64-bit)",
      "macOS 10.15 or later",
      "Ubuntu 18.04 LTS or later"
    ]
  },
  {
    category: "Processor",
    icon: Cpu,
    requirements: [
      "Intel Core i5-8400 or AMD Ryzen 5 2600",
      "AVX2 instruction set support required",
      "Multi-core processor recommended"
    ]
  },
  {
    category: "Memory",
    icon: MemoryStick,
    requirements: [
      "8 GB RAM minimum",
      "16 GB RAM recommended",
      "32 GB RAM for optimal performance"
    ]
  },
  {
    category: "Storage",
    icon: HardDrive,
    requirements: [
      "10 GB free space for application",
      "Additional 20-50 GB for models",
      "SSD recommended for faster loading"
    ]
  }
];

const installationSteps = [
  {
    step: 1,
    title: "Download DreamBeesArt",
    description: "Get the latest version from our official download page",
    details: [
      "Visit the download page",
      "Select your operating system",
      "Choose between installer or portable version"
    ]
  },
  {
    step: 2,
    title: "Run the Installer",
    description: "Follow the installation wizard",
    details: [
      "Double-click the downloaded file",
      "Accept the license agreement",
      "Choose installation directory",
      "Select additional components"
    ]
  },
  {
    step: 3,
    title: "Initial Setup",
    description: "Configure DreamBeesArt for first use",
    details: [
      "Launch the application",
      "Complete the setup wizard",
      "Download recommended models",
      "Configure GPU settings (if available)"
    ]
  },
  {
    step: 4,
    title: "Verify Installation",
    description: "Ensure everything is working correctly",
    details: [
      "Test image generation",
      "Check model loading",
      "Verify GPU acceleration",
      "Run system diagnostics"
    ]
  }
];

const commonIssues = [
  {
    issue: "Installation fails with permission error",
    solution: "Run the installer as administrator (Windows) or with sudo (macOS/Linux)",
    icon: AlertCircle
  },
  {
    issue: "Application won't start after installation",
    solution: "Check system requirements and ensure all dependencies are installed",
    icon: AlertCircle
  },
  {
    issue: "Models won't download",
    solution: "Check internet connection and firewall settings",
    icon: AlertCircle
  },
  {
    issue: "GPU not detected",
    solution: "Update graphics drivers and ensure CUDA/OpenCL is properly installed",
    icon: AlertCircle
  }
];

export default function InstallationPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-green-500 to-blue-500 rounded-xl flex items-center justify-center mr-4">
                <Download className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Installation Guide</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Step-by-step instructions to get DreamBeesArt up and running
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Beginner Friendly
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Monitor className="w-3 h-3 mr-1" />
                Cross Platform
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <ExternalLink className="w-3 h-3 mr-1" />
                15 min setup
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* System Requirements */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">System Requirements</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {systemRequirements.map((req, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <req.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{req.category}</h3>
                </div>
                <ul className="space-y-2">
                  {req.requirements.map((requirement, reqIndex) => (
                    <li key={reqIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                      {requirement}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Installation Steps */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Installation Steps</h2>
          <div className="space-y-8">
            {installationSteps.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <span className="text-white font-bold text-lg">{step.step}</span>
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

        {/* Common Issues */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Common Installation Issues</h2>
          <div className="space-y-4">
            {commonIssues.map((issue, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center mr-4 flex-shrink-0">
                    <issue.icon className="w-5 h-5 text-orange-600" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">{issue.issue}</h3>
                    <p className="text-gray-600">{issue.solution}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Download CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="text-center bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Ready to Get Started?</h2>
          <p className="text-xl mb-8 opacity-90">
            Download DreamBeesArt now and start creating amazing AI-generated artwork.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100"
            >
              <Download className="w-5 h-5 mr-2" />
              Download Now
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-blue-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              View System Requirements
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
