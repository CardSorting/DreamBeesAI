"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Zap, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Cpu,
  MemoryStick,
  HardDrive,
  Monitor,
  Settings,
  Gauge,
  Thermometer,
  Battery
} from "lucide-react";
import Link from "next/link";

const performanceFactors = [
  {
    factor: "GPU Acceleration",
    icon: Zap,
    description: "Leverage GPU for faster generation",
    impact: "High",
    optimization: [
      "Use compatible GPU (NVIDIA RTX, AMD RX, Apple Silicon)",
      "Update graphics drivers regularly",
      "Enable CUDA/OpenCL support",
      "Use appropriate precision (FP16 vs FP32)"
    ]
  },
  {
    factor: "Memory Management",
    icon: MemoryStick,
    description: "Optimize RAM usage for better performance",
    impact: "High",
    optimization: [
      "Close unnecessary applications",
      "Use memory-efficient models",
      "Enable memory optimization settings",
      "Consider upgrading RAM if needed"
    ]
  },
  {
    factor: "Storage Speed",
    icon: HardDrive,
    description: "Fast storage improves model loading",
    impact: "Medium",
    optimization: [
      "Use SSD for model storage",
      "Keep models on fast drives",
      "Defragment HDDs regularly",
      "Use NVMe SSDs for best performance"
    ]
  },
  {
    factor: "CPU Performance",
    icon: Cpu,
    description: "CPU affects overall system responsiveness",
    impact: "Medium",
    optimization: [
      "Use multi-core processors",
      "Enable CPU optimizations",
      "Close background processes",
      "Consider CPU-only generation for compatibility"
    ]
  }
];

const optimizationSettings = [
  {
    category: "Generation Settings",
    icon: Settings,
    optimizations: [
      {
        setting: "Steps",
        description: "Reduce steps for faster generation",
        impact: "High",
        recommendation: "Use 20-30 steps for quick previews, 50+ for final quality"
      },
      {
        setting: "Image Size",
        description: "Smaller images generate faster",
        impact: "High",
        recommendation: "Use 512x512 for testing, 1024x1024 for final output"
      },
      {
        setting: "Batch Size",
        description: "Optimize batch size for your hardware",
        impact: "Medium",
        recommendation: "Start with 1, increase based on available memory"
      },
      {
        setting: "Precision",
        description: "Use FP16 for faster generation",
        impact: "Medium",
        recommendation: "FP16 for speed, FP32 for maximum quality"
      }
    ]
  },
  {
    category: "System Settings",
    icon: Monitor,
    optimizations: [
      {
        setting: "GPU Memory",
        description: "Optimize GPU memory allocation",
        impact: "High",
        recommendation: "Set to 80-90% of available VRAM"
      },
      {
        setting: "CPU Cores",
        description: "Use all available CPU cores",
        impact: "Medium",
        recommendation: "Enable all cores for parallel processing"
      },
      {
        setting: "Power Plan",
        description: "Use high-performance power plan",
        impact: "Medium",
        recommendation: "Set to 'High Performance' on Windows"
      },
      {
        setting: "Background Apps",
        description: "Close unnecessary background applications",
        impact: "Medium",
        recommendation: "Disable startup programs and background services"
      }
    ]
  }
];

const performanceBenchmarks = [
  {
    hardware: "NVIDIA RTX 4090",
    specs: "24GB VRAM, 16,384 CUDA cores",
    performance: {
      "512x512": "2-3 seconds",
      "1024x1024": "4-6 seconds",
      "2048x2048": "8-12 seconds"
    },
    rating: "Excellent"
  },
  {
    hardware: "NVIDIA RTX 3080",
    specs: "10GB VRAM, 8,704 CUDA cores",
    performance: {
      "512x512": "3-5 seconds",
      "1024x1024": "6-10 seconds",
      "2048x2048": "15-25 seconds"
    },
    rating: "Very Good"
  },
  {
    hardware: "Apple M2 Max",
    specs: "32GB unified memory, 38-core GPU",
    performance: {
      "512x512": "4-6 seconds",
      "1024x1024": "8-12 seconds",
      "2048x2048": "20-30 seconds"
    },
    rating: "Good"
  },
  {
    hardware: "CPU Only (Intel i7-12700K)",
    specs: "12 cores, 32GB RAM",
    performance: {
      "512x512": "30-45 seconds",
      "1024x1024": "60-90 seconds",
      "2048x2048": "3-5 minutes"
    },
    rating: "Basic"
  }
];

const monitoringTools = [
  {
    tool: "Built-in Monitor",
    icon: Gauge,
    description: "Real-time performance monitoring",
    features: [
      "GPU utilization tracking",
      "Memory usage monitoring",
      "Generation speed metrics",
      "Temperature monitoring"
    ]
  },
  {
    tool: "System Task Manager",
    icon: Monitor,
    description: "Monitor system resources",
    features: [
      "CPU and memory usage",
      "GPU utilization",
      "Disk activity",
      "Network usage"
    ]
  },
  {
    tool: "GPU Monitoring",
    icon: Thermometer,
    description: "Specialized GPU monitoring tools",
    features: [
      "GPU temperature tracking",
      "VRAM usage monitoring",
      "Clock speed monitoring",
      "Power consumption tracking"
    ]
  }
];

const troubleshootingTips = [
  {
    issue: "Slow Generation Speed",
    solutions: [
      "Check GPU utilization - should be 90%+",
      "Update graphics drivers",
      "Reduce image resolution or steps",
      "Close other GPU-intensive applications",
      "Check for thermal throttling"
    ]
  },
  {
    issue: "Out of Memory Errors",
    solutions: [
      "Reduce batch size to 1",
      "Use smaller image dimensions",
      "Enable memory optimization",
      "Close other applications",
      "Consider upgrading RAM/VRAM"
    ]
  },
  {
    issue: "System Overheating",
    solutions: [
      "Check GPU/CPU temperatures",
      "Clean dust from cooling systems",
      "Improve case ventilation",
      "Reduce ambient temperature",
      "Consider better cooling solutions"
    ]
  },
  {
    issue: "Inconsistent Performance",
    solutions: [
      "Check for background processes",
      "Monitor system temperatures",
      "Update all drivers",
      "Check for Windows updates",
      "Run system diagnostics"
    ]
  }
];

export default function PerformancePage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-yellow-500 to-orange-500 rounded-xl flex items-center justify-center mr-4">
                <Zap className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Performance Tuning</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Optimize DreamBeesArt for maximum performance
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-yellow-500 text-yellow-600">
                <Zap className="w-3 h-3 mr-1" />
                Optimization
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Cpu className="w-3 h-3 mr-1" />
                Hardware
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Gauge className="w-3 h-3 mr-1" />
                Monitoring
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Performance Factors */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Performance Factors</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {performanceFactors.map((factor, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center">
                    <div className="w-10 h-10 bg-yellow-100 rounded-lg flex items-center justify-center mr-3">
                      <factor.icon className="w-5 h-5 text-yellow-600" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">{factor.factor}</h3>
                      <p className="text-gray-600">{factor.description}</p>
                    </div>
                  </div>
                  <Badge 
                    variant={factor.impact === 'High' ? 'default' : 'outline'}
                    className={factor.impact === 'High' ? 'bg-red-500' : ''}
                  >
                    {factor.impact} Impact
                  </Badge>
                </div>
                <ul className="space-y-2">
                  {factor.optimization.map((opt, optIndex) => (
                    <li key={optIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-yellow-500 mr-2 flex-shrink-0" />
                      {opt}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Optimization Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Optimization Settings</h2>
          <div className="space-y-8">
            {optimizationSettings.map((category, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-center mb-6">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                    <category.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900">{category.category}</h3>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {category.optimizations.map((opt, optIndex) => (
                    <div key={optIndex} className="border-l-4 border-blue-200 pl-4">
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="font-semibold text-gray-900">{opt.setting}</h4>
                        <Badge 
                          variant={opt.impact === 'High' ? 'default' : 'outline'}
                          className={opt.impact === 'High' ? 'bg-orange-500' : ''}
                        >
                          {opt.impact}
                        </Badge>
                      </div>
                      <p className="text-gray-600 mb-2">{opt.description}</p>
                      <div className="bg-blue-50 rounded-lg p-2">
                        <p className="text-sm text-blue-700">
                          <strong>Recommendation:</strong> {opt.recommendation}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Performance Benchmarks */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Performance Benchmarks</h2>
          <div className="space-y-6">
            {performanceBenchmarks.map((benchmark, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{benchmark.hardware}</h3>
                    <p className="text-gray-600">{benchmark.specs}</p>
                  </div>
                  <Badge 
                    variant={benchmark.rating === 'Excellent' ? 'default' : 'outline'}
                    className={
                      benchmark.rating === 'Excellent' ? 'bg-green-500' :
                      benchmark.rating === 'Very Good' ? 'bg-blue-500' :
                      benchmark.rating === 'Good' ? 'bg-yellow-500' : 'bg-gray-500'
                    }
                  >
                    {benchmark.rating}
                  </Badge>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {Object.entries(benchmark.performance).map(([resolution, time]) => (
                    <div key={resolution} className="bg-gray-50 rounded-lg p-3 text-center">
                      <div className="font-semibold text-gray-900">{resolution}</div>
                      <div className="text-sm text-gray-600">{time}</div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Monitoring Tools */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Performance Monitoring</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {monitoringTools.map((tool, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-3">
                    <tool.icon className="w-5 h-5 text-green-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{tool.tool}</h3>
                </div>
                <p className="text-gray-600 mb-4">{tool.description}</p>
                <ul className="space-y-2">
                  {tool.features.map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                      {feature}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Troubleshooting Tips */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Performance Troubleshooting</h2>
          <div className="space-y-6">
            {troubleshootingTips.map((tip, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">{tip.issue}</h3>
                <ul className="space-y-2">
                  {tip.solutions.map((solution, solutionIndex) => (
                    <li key={solutionIndex} className="flex items-start text-gray-600">
                      <CheckCircle className="w-4 h-4 text-yellow-500 mr-2 flex-shrink-0 mt-0.5" />
                      {solution}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Performance Optimization CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="text-center bg-gradient-to-r from-yellow-500 to-orange-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Optimize Your Performance</h2>
          <p className="text-xl mb-8 opacity-90">
            Get the most out of your hardware and achieve faster generation times.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-orange-600 hover:bg-gray-100"
            >
              <Gauge className="w-5 h-5 mr-2" />
              Run Benchmark
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-orange-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Performance Guide
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
