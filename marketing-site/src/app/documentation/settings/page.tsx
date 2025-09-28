"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Settings, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Sliders,
  Zap,
  Image,
  Monitor,
  Cpu,
  Palette,
  Save
} from "lucide-react";
import Link from "next/link";

const generationSettings = [
  {
    category: "Image Dimensions",
    icon: Image,
    description: "Control the size and aspect ratio of generated images",
    settings: [
      {
        name: "Width & Height",
        description: "Set custom dimensions (512x512 to 2048x2048)",
        default: "1024x1024",
        impact: "Higher resolution = longer generation time"
      },
      {
        name: "Aspect Ratio",
        description: "Choose from common ratios or custom",
        default: "1:1 (Square)",
        impact: "Affects composition and framing"
      },
      {
        name: "Batch Size",
        description: "Number of images to generate at once",
        default: "1",
        impact: "More images = more memory usage"
      }
    ]
  },
  {
    category: "Quality Settings",
    icon: Zap,
    description: "Fine-tune generation quality and detail",
    settings: [
      {
        name: "Steps",
        description: "Number of denoising steps (20-150)",
        default: "50",
        impact: "More steps = better quality, longer time"
      },
      {
        name: "Guidance Scale",
        description: "How closely to follow the prompt (1-30)",
        default: "7.5",
        impact: "Higher = more prompt adherence"
      },
      {
        name: "Seed",
        description: "Random seed for reproducible results",
        default: "Random",
        impact: "Same seed = same image (with same settings)"
      }
    ]
  },
  {
    category: "Performance",
    icon: Cpu,
    description: "Optimize generation speed and resource usage",
    settings: [
      {
        name: "GPU Acceleration",
        description: "Use GPU for faster generation",
        default: "Enabled",
        impact: "Significantly faster with compatible GPU"
      },
      {
        name: "Memory Optimization",
        description: "Reduce memory usage for lower-end systems",
        default: "Balanced",
        impact: "Lower memory = slower generation"
      },
      {
        name: "Precision",
        description: "Float precision for calculations",
        default: "FP16",
        impact: "FP32 = more accurate, FP16 = faster"
      }
    ]
  }
];

const outputSettings = [
  {
    category: "File Format",
    icon: Save,
    description: "Choose how images are saved",
    options: [
      { format: "PNG", description: "Lossless, larger files, supports transparency" },
      { format: "JPEG", description: "Compressed, smaller files, no transparency" },
      { format: "WebP", description: "Modern format, good compression" }
    ]
  },
  {
    category: "Naming Convention",
    icon: Image,
    description: "How generated images are named",
    options: [
      { format: "Timestamp", description: "YYYY-MM-DD_HH-MM-SS.png" },
      { format: "Prompt-based", description: "First few words of prompt" },
      { format: "Sequential", description: "image_001.png, image_002.png" }
    ]
  },
  {
    category: "Metadata",
    icon: Settings,
    description: "Information embedded in image files",
    options: [
      { format: "Full Settings", description: "All generation parameters" },
      { format: "Prompt Only", description: "Just the text prompt" },
      { format: "None", description: "No metadata embedded" }
    ]
  }
];

const uiSettings = [
  {
    category: "Appearance",
    icon: Palette,
    description: "Customize the visual appearance",
    options: [
      "Dark theme / Light theme",
      "Custom color schemes",
      "Font size adjustments",
      "High contrast mode"
    ]
  },
  {
    category: "Layout",
    icon: Monitor,
    description: "Arrange interface elements",
    options: [
      "Collapsible sidebars",
      "Adjustable panel sizes",
      "Customizable toolbar",
      "Multiple workspace layouts"
    ]
  },
  {
    category: "Behavior",
    icon: Sliders,
    description: "Application behavior and workflow",
    options: [
      "Auto-save generated images",
      "Show generation progress",
      "Play sound notifications",
      "Remember last settings"
    ]
  }
];

const advancedSettings = [
  {
    setting: "CFG Scale",
    description: "Controls how closely the model follows your prompt",
    range: "1-30",
    recommended: "7-12",
    tip: "Higher values make the model follow prompts more strictly"
  },
  {
    setting: "Sampler",
    description: "Algorithm used for the denoising process",
    options: ["DPM++ 2M", "Euler A", "DDIM", "LMS"],
    recommended: "DPM++ 2M",
    tip: "Different samplers produce different styles and speeds"
  },
  {
    setting: "VAE",
    description: "Variational Autoencoder for color and detail",
    options: ["Auto", "Custom VAE", "None"],
    recommended: "Auto",
    tip: "Custom VAE can improve color accuracy and detail"
  },
  {
    setting: "Clip Skip",
    description: "Skip layers in the text encoder",
    range: "1-12",
    recommended: "1-2",
    tip: "Higher values can change prompt interpretation"
  }
];

export default function SettingsPage() {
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
              <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-cyan-500 rounded-xl flex items-center justify-center mr-4">
                <Settings className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Generation Settings</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Configure generation parameters for optimal results
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Settings className="w-3 h-3 mr-1" />
                Configuration
              </Badge>
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Zap className="w-3 h-3 mr-1" />
                Performance
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Sliders className="w-3 h-3 mr-1" />
                Advanced
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Generation Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Core Generation Settings</h2>
          <div className="space-y-8">
            {generationSettings.map((category, index) => (
              <div key={index} className="bg-white rounded-xl p-8 shadow-lg border border-gray-100">
                <div className="flex items-center mb-6">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-4">
                    <category.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <div>
                    <h3 className="text-xl font-semibold text-gray-900">{category.category}</h3>
                    <p className="text-gray-600">{category.description}</p>
                  </div>
                </div>
                
                <div className="space-y-4">
                  {category.settings.map((setting, settingIndex) => (
                    <div key={settingIndex} className="border-l-4 border-blue-200 pl-6">
                      <div className="flex items-start justify-between mb-2">
                        <h4 className="font-semibold text-gray-900">{setting.name}</h4>
                        <Badge variant="outline" className="text-xs">
                          {setting.default}
                        </Badge>
                      </div>
                      <p className="text-gray-600 mb-2">{setting.description}</p>
                      <p className="text-sm text-gray-500 italic">
                        <strong>Impact:</strong> {setting.impact}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Output Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Output Settings</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {outputSettings.map((category, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center mr-3">
                    <category.icon className="w-4 h-4 text-green-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{category.category}</h3>
                </div>
                <p className="text-gray-600 mb-4">{category.description}</p>
                <div className="space-y-2">
                  {category.options.map((option, optionIndex) => (
                    <div key={optionIndex} className="text-sm">
                      <div className="font-medium text-gray-900">{option.format}</div>
                      <div className="text-gray-600">{option.description}</div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* UI Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Interface Settings</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {uiSettings.map((category, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-8 h-8 bg-purple-100 rounded-lg flex items-center justify-center mr-3">
                    <category.icon className="w-4 h-4 text-purple-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{category.category}</h3>
                </div>
                <p className="text-gray-600 mb-4">{category.description}</p>
                <ul className="space-y-2">
                  {category.options.map((option, optionIndex) => (
                    <li key={optionIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-purple-500 mr-2 flex-shrink-0" />
                      {option}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Advanced Settings */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Advanced Parameters</h2>
          <div className="space-y-6">
            {advancedSettings.map((setting, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{setting.setting}</h3>
                    <p className="text-gray-600">{setting.description}</p>
                  </div>
                  <div className="text-right">
                    {setting.range && (
                      <Badge variant="outline" className="mb-2">
                        Range: {setting.range}
                      </Badge>
                    )}
                    {setting.options && (
                      <div className="text-sm text-gray-500">
                        Options: {setting.options.join(", ")}
                      </div>
                    )}
                  </div>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-blue-50 rounded-lg p-3">
                    <p className="text-sm text-blue-700">
                      <strong>Recommended:</strong> {setting.recommended}
                    </p>
                  </div>
                  <div className="bg-green-50 rounded-lg p-3">
                    <p className="text-sm text-green-700">
                      <strong>Tip:</strong> {setting.tip}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Settings Presets CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="text-center bg-gradient-to-r from-blue-500 to-cyan-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Save Your Settings</h2>
          <p className="text-xl mb-8 opacity-90">
            Create custom presets for different types of generations and share them with the community.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100"
            >
              <Save className="w-5 h-5 mr-2" />
              Create Preset
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-blue-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              Browse Presets
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
