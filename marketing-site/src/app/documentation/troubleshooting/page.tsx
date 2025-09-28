"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Wrench, 
  CheckCircle, 
  AlertCircle,
  ArrowLeft,
  ExternalLink,
  Search,
  RefreshCw,
  Download,
  Monitor,
  Zap
} from "lucide-react";
import Link from "next/link";

const commonIssues = [
  {
    category: "Installation Issues",
    icon: Download,
    issues: [
      {
        problem: "Installation fails with permission error",
        solution: "Run the installer as administrator (Windows) or with sudo (macOS/Linux)",
        steps: [
          "Right-click the installer and select 'Run as administrator'",
          "Or open terminal and run: sudo ./DreamBeesArt-installer",
          "Ensure you have sufficient disk space (10+ GB)"
        ]
      },
      {
        problem: "Application won't start after installation",
        solution: "Check system requirements and dependencies",
        steps: [
          "Verify your system meets minimum requirements",
          "Update graphics drivers",
          "Install Visual C++ Redistributable (Windows)",
          "Check Windows Defender/Antivirus exclusions"
        ]
      }
    ]
  },
  {
    category: "Performance Issues",
    icon: Zap,
    issues: [
      {
        problem: "Very slow image generation",
        solution: "Optimize system resources and settings",
        steps: [
          "Close unnecessary applications to free RAM",
          "Check GPU temperature and cooling",
          "Update graphics drivers",
          "Reduce image resolution or steps",
          "Enable GPU acceleration if available"
        ]
      },
      {
        problem: "Application crashes during generation",
        solution: "Check memory usage and system stability",
        steps: [
          "Monitor RAM usage during generation",
          "Check for overheating",
          "Update to latest version",
          "Try reducing batch size",
          "Check Windows Event Viewer for errors"
        ]
      }
    ]
  },
  {
    category: "Model Issues",
    icon: Download,
    issues: [
      {
        problem: "Models won't download",
        solution: "Check internet connection and firewall settings",
        steps: [
          "Verify internet connection is stable",
          "Check firewall/antivirus settings",
          "Try downloading from browser first",
          "Clear application cache",
          "Check available disk space"
        ]
      },
      {
        problem: "Models load but generation fails",
        solution: "Verify model integrity and compatibility",
        steps: [
          "Re-download the problematic model",
          "Check model file size matches expected",
          "Verify model format compatibility",
          "Try a different model",
          "Check application logs for errors"
        ]
      }
    ]
  },
  {
    category: "Display Issues",
    icon: Monitor,
    issues: [
      {
        problem: "Interface appears blurry or scaled incorrectly",
        solution: "Adjust display scaling settings",
        steps: [
          "Check Windows display scaling (100%, 125%, 150%)",
          "Set application to 'Override high DPI scaling'",
          "Update graphics drivers",
          "Try different resolution settings"
        ]
      },
      {
        problem: "Generated images appear corrupted",
        solution: "Check GPU memory and drivers",
        steps: [
          "Update graphics drivers",
          "Check GPU memory usage",
          "Try CPU-only generation",
          "Reduce image resolution",
          "Check for GPU overheating"
        ]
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
    details: [
      "Open System Information (Windows) or About This Mac",
      "Check RAM, CPU, and storage space",
      "Verify operating system version",
      "Check available disk space (50+ GB recommended)"
    ]
  },
  {
    step: 2,
    title: "Update Drivers",
    description: "Ensure all drivers are up to date",
    icon: RefreshCw,
    details: [
      "Update graphics drivers (NVIDIA/AMD/Intel)",
      "Update Windows/macOS to latest version",
      "Check for BIOS/UEFI updates",
      "Install latest Visual C++ Redistributable"
    ]
  },
  {
    step: 3,
    title: "Check Application Logs",
    description: "Review error logs for specific issues",
    icon: Search,
    details: [
      "Open DreamBeesArt logs folder",
      "Look for error messages or warnings",
      "Check Windows Event Viewer",
      "Note any specific error codes"
    ]
  },
  {
    step: 4,
    title: "Test with Minimal Settings",
    description: "Try basic configuration to isolate issues",
    icon: Wrench,
    details: [
      "Use default model and settings",
      "Generate small images (512x512)",
      "Try CPU-only generation",
      "Test with different prompts"
    ]
  }
];

const supportResources = [
  {
    title: "Community Forum",
    description: "Get help from other users and share solutions",
    icon: ExternalLink,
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

export default function TroubleshootingPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-red-500 to-orange-500 rounded-xl flex items-center justify-center mr-4">
                <Wrench className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Troubleshooting Guide</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Solutions to common issues and problems
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-red-500 text-red-600">
                <AlertCircle className="w-3 h-3 mr-1" />
                Common Issues
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Search className="w-3 h-3 mr-1" />
                Step-by-Step
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Verified Solutions
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Common Issues */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Common Issues & Solutions</h2>
          <div className="space-y-8">
            {commonIssues.map((category, categoryIndex) => (
              <div key={categoryIndex} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-center mb-6">
                  <div className="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center mr-4">
                    <category.icon className="w-6 h-6 text-red-600" />
                  </div>
                  <h3 className="text-2xl font-semibold text-gray-900">{category.category}</h3>
                </div>
                
                <div className="space-y-6">
                  {category.issues.map((issue, issueIndex) => (
                    <div key={issueIndex} className="border-l-4 border-red-200 pl-6">
                      <h4 className="text-lg font-semibold text-gray-900 mb-2">{issue.problem}</h4>
                      <p className="text-gray-600 mb-4">{issue.solution}</p>
                      <div className="bg-gray-50 rounded-lg p-4">
                        <h5 className="font-semibold text-gray-900 mb-2">Steps to resolve:</h5>
                        <ol className="space-y-2">
                          {issue.steps.map((step, stepIndex) => (
                            <li key={stepIndex} className="flex items-start text-gray-600">
                              <span className="w-6 h-6 bg-red-100 text-red-600 rounded-full flex items-center justify-center text-sm font-semibold mr-3 flex-shrink-0 mt-0.5">
                                {stepIndex + 1}
                              </span>
                              {step}
                            </li>
                          ))}
                        </ol>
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
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">System Diagnostic Steps</h2>
          <div className="space-y-8">
            {diagnosticSteps.map((step, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-start">
                  <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center mr-6 flex-shrink-0">
                    <step.icon className="w-6 h-6 text-white" />
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">{step.title}</h3>
                    <p className="text-gray-600 mb-4">{step.description}</p>
                    <ul className="space-y-2">
                      {step.details.map((detail, detailIndex) => (
                        <li key={detailIndex} className="flex items-center text-gray-600">
                          <CheckCircle className="w-4 h-4 text-blue-500 mr-2 flex-shrink-0" />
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

        {/* Support Resources */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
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

        {/* Still Need Help CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="text-center bg-gradient-to-r from-red-500 to-orange-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Still Having Issues?</h2>
          <p className="text-xl mb-8 opacity-90">
            Our support team and community are here to help you get back to creating.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-red-600 hover:bg-gray-100"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Join Discord
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-red-600"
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
