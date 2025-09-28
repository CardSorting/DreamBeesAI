"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Monitor, 
  CheckCircle, 
  AlertCircle,
  ArrowLeft,
  ExternalLink,
  Cpu,
  MemoryStick,
  HardDrive,
  Zap,
  Thermometer
} from "lucide-react";
import Link from "next/link";

const minimumRequirements = [
  {
    category: "Operating System",
    icon: Monitor,
    requirements: [
      "Windows 10 (64-bit) or later",
      "macOS 10.15 Catalina or later", 
      "Ubuntu 18.04 LTS or later",
      "Other Linux distributions with glibc 2.17+"
    ]
  },
  {
    category: "Processor",
    icon: Cpu,
    requirements: [
      "Intel Core i5-8400 or AMD Ryzen 5 2600",
      "AVX2 instruction set support",
      "4+ CPU cores recommended",
      "2.8 GHz base clock speed"
    ]
  },
  {
    category: "Memory",
    icon: MemoryStick,
    requirements: [
      "8 GB RAM minimum",
      "DDR4 memory recommended",
      "Dual-channel configuration preferred",
      "16 GB for optimal performance"
    ]
  },
  {
    category: "Storage",
    icon: HardDrive,
    requirements: [
      "10 GB free space for application",
      "Additional 20 GB for base models",
      "SSD recommended for faster loading",
      "50+ GB for full model collection"
    ]
  }
];

const recommendedRequirements = [
  {
    category: "Operating System",
    icon: Monitor,
    requirements: [
      "Windows 11 (64-bit)",
      "macOS 12 Monterey or later",
      "Ubuntu 20.04 LTS or later",
      "Latest security updates installed"
    ]
  },
  {
    category: "Processor",
    icon: Cpu,
    requirements: [
      "Intel Core i7-10700K or AMD Ryzen 7 3700X",
      "8+ CPU cores",
      "3.6+ GHz base clock speed",
      "AVX2 and AVX-512 support"
    ]
  },
  {
    category: "Memory",
    icon: MemoryStick,
    requirements: [
      "32 GB RAM",
      "DDR4-3200 or faster",
      "Dual-channel or quad-channel configuration",
      "Low latency timings preferred"
    ]
  },
  {
    category: "Storage",
    icon: HardDrive,
    requirements: [
      "NVMe SSD with 1 TB+ capacity",
      "3,500+ MB/s read speeds",
      "100+ GB free space",
      "Separate drive for models recommended"
    ]
  }
];

const gpuRequirements = [
  {
    type: "NVIDIA GPU",
    icon: Zap,
    requirements: [
      "GTX 1060 6GB or better",
      "RTX 3060 12GB recommended",
      "RTX 4080+ for best performance",
      "8+ GB VRAM for high-resolution generation"
    ],
    notes: "CUDA 11.8+ and cuDNN support required"
  },
  {
    type: "AMD GPU", 
    icon: Zap,
    requirements: [
      "RX 580 8GB or better",
      "RX 6700 XT recommended",
      "RX 7800 XT+ for best performance",
      "8+ GB VRAM for high-resolution generation"
    ],
    notes: "ROCm support required (Linux) or DirectML (Windows)"
  },
  {
    type: "Apple Silicon",
    icon: Zap,
    requirements: [
      "M1 Pro or better",
      "M2 Max recommended",
      "M3 Ultra for best performance",
      "16+ GB unified memory"
    ],
    notes: "Metal Performance Shaders support required"
  }
];

const performanceTips = [
  {
    tip: "Close unnecessary applications",
    description: "Free up RAM and CPU resources for better generation speed",
    icon: CheckCircle
  },
  {
    tip: "Use SSD storage",
    description: "Store models on SSD for faster loading times",
    icon: CheckCircle
  },
  {
    tip: "Update graphics drivers",
    description: "Keep GPU drivers updated for optimal performance",
    icon: CheckCircle
  },
  {
    tip: "Monitor temperatures",
    description: "Ensure proper cooling to prevent thermal throttling",
    icon: Thermometer
  }
];

export default function RequirementsPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-indigo-500 rounded-xl flex items-center justify-center mr-4">
                <Monitor className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">System Requirements</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Hardware and software requirements for optimal performance
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Monitor className="w-3 h-3 mr-1" />
                Cross Platform
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                GPU Accelerated
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Zap className="w-3 h-3 mr-1" />
                Optimized
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Minimum Requirements */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <div className="flex items-center mb-8">
            <AlertCircle className="w-8 h-8 text-orange-500 mr-3" />
            <h2 className="text-3xl font-bold text-gray-900">Minimum Requirements</h2>
          </div>
          <p className="text-gray-600 mb-8">
            These are the absolute minimum specifications needed to run DreamBeesArt. 
            Performance may be limited with these specifications.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {minimumRequirements.map((req, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center mr-3">
                    <req.icon className="w-5 h-5 text-orange-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{req.category}</h3>
                </div>
                <ul className="space-y-2">
                  {req.requirements.map((requirement, reqIndex) => (
                    <li key={reqIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-orange-500 mr-2 flex-shrink-0" />
                      {requirement}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Recommended Requirements */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <div className="flex items-center mb-8">
            <CheckCircle className="w-8 h-8 text-green-500 mr-3" />
            <h2 className="text-3xl font-bold text-gray-900">Recommended Requirements</h2>
          </div>
          <p className="text-gray-600 mb-8">
            These specifications will provide smooth performance and allow you to take 
            full advantage of DreamBeesArt&apos;s features.
          </p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {recommendedRequirements.map((req, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-3">
                    <req.icon className="w-5 h-5 text-green-600" />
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

        {/* GPU Requirements */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <div className="flex items-center mb-8">
            <Zap className="w-8 h-8 text-purple-500 mr-3" />
            <h2 className="text-3xl font-bold text-gray-900">GPU Requirements</h2>
          </div>
          <p className="text-gray-600 mb-8">
            GPU acceleration significantly improves generation speed. While not required, 
            it&apos;s highly recommended for the best experience.
          </p>
          <div className="space-y-6">
            {gpuRequirements.map((gpu, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center mr-3">
                    <gpu.icon className="w-5 h-5 text-purple-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{gpu.type}</h3>
                </div>
                <ul className="space-y-2 mb-4">
                  {gpu.requirements.map((requirement, reqIndex) => (
                    <li key={reqIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-purple-500 mr-2 flex-shrink-0" />
                      {requirement}
                    </li>
                  ))}
                </ul>
                <div className="bg-blue-50 rounded-lg p-3">
                  <p className="text-sm text-blue-700">
                    <strong>Note:</strong> {gpu.notes}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Performance Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Performance Optimization Tips</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {performanceTips.map((tip, index) => (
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

        {/* System Check CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="text-center bg-gradient-to-r from-blue-500 to-indigo-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Check Your System</h2>
          <p className="text-xl mb-8 opacity-90">
            Not sure if your system meets the requirements? Use our system checker tool.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100"
            >
              <Monitor className="w-5 h-5 mr-2" />
              System Checker
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-blue-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Download Now
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
