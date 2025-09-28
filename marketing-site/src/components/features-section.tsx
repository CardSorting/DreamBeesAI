"use client";

import { motion } from "framer-motion";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { 
  Cpu, 
  Zap, 
  Palette, 
  Download, 
  Settings, 
  Image as ImageIcon,
  Layers,
  Sparkles,
  Lock,
  Monitor,
  Wand2,
  Code,
  Globe
} from "lucide-react";

const features = [
  {
    icon: Code,
    title: "OpenAI-Compatible API",
    description: "Integrate AI image generation into your applications with our fully compatible OpenAI API. Drop-in replacement for DALL-E with local processing.",
    badge: "Developer Ready",
    color: "text-blue-500"
  },
  {
    icon: Cpu,
    title: "Local AI Processing",
    description: "All image generation happens on your device. No data sent to external servers, ensuring complete privacy and security.",
    badge: "Privacy First",
    color: "text-green-400"
  },
  {
    icon: Zap,
    title: "Lightning Fast Generation",
    description: "Optimized Stable Diffusion models with GPU acceleration deliver stunning results in seconds, not minutes.",
    badge: "Performance",
    color: "text-yellow-400"
  },
  {
    icon: Palette,
    title: "Multiple AI Models",
    description: "Choose from SD1.5, SDXL, and V-prediction models. Each optimized for different styles and use cases.",
    badge: "Versatility",
    color: "text-purple-400"
  },
  {
    icon: Settings,
    title: "Advanced Controls",
    description: "Fine-tune every aspect of generation: steps, guidance scale, schedulers, and LoRA scaling for perfect results.",
    badge: "Professional",
    color: "text-blue-400"
  },
  {
    icon: ImageIcon,
    title: "High-Resolution Output",
    description: "Generate images up to 1024x1024 pixels with professional quality suitable for print and digital use.",
    badge: "Quality",
    color: "text-pink-400"
  },
  {
    icon: Layers,
    title: "LoRA Model Support",
    description: "Enhance your creations with LoRA models for specific styles, characters, or artistic techniques.",
    badge: "Enhanced",
    color: "text-indigo-400"
  },
  {
    icon: Monitor,
    title: "Native Desktop App",
    description: "Built with Tauri for a native desktop experience. Fast, secure, and integrated with your operating system.",
    badge: "Native",
    color: "text-cyan-400"
  },
  {
    icon: Wand2,
    title: "Real-time Streaming",
    description: "Watch your images come to life with real-time progress updates and streaming generation.",
    badge: "Interactive",
    color: "text-orange-400"
  },
  {
    icon: Lock,
    title: "Session Management",
    description: "Automatic session persistence, generation history, and user preferences saved locally on your device.",
    badge: "Persistent",
    color: "text-emerald-400"
  },
  {
    icon: Globe,
    title: "REST API Access",
    description: "Full REST API with comprehensive documentation, rate limiting, and enterprise-grade reliability for production applications.",
    badge: "Enterprise",
    color: "text-purple-500"
  }
];

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1
    }
  }
};

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6
    }
  }
};

export default function FeaturesSection() {
  return (
    <section id="features" className="py-24 bg-gradient-to-b from-slate-50 to-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <Badge variant="secondary" className="mb-4 px-4 py-2 text-sm font-medium">
            <Sparkles className="w-4 h-4 mr-2" />
            Powerful Features
          </Badge>
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
            Everything You Need for
            <span className="block bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Professional AI Art
            </span>
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            DreamBeesArt combines cutting-edge AI technology with intuitive design 
            to deliver a professional-grade image generation experience.
          </p>
        </motion.div>

        {/* Features grid */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8"
        >
          {features.map((feature, index) => (
            <motion.div key={index} variants={itemVariants}>
              <Card className="h-full hover:shadow-xl transition-all duration-300 border-0 shadow-lg bg-white/80 backdrop-blur-sm">
                <CardHeader className="pb-4">
                  <div className="flex items-center justify-between mb-4">
                    <div className={`p-3 rounded-lg bg-gray-100 ${feature.color}`}>
                      <feature.icon className="w-6 h-6" />
                    </div>
                    <Badge variant="outline" className="text-xs">
                      {feature.badge}
                    </Badge>
                  </div>
                  <CardTitle className="text-xl font-semibold text-gray-900">
                    {feature.title}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-gray-600 leading-relaxed">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </motion.div>

        {/* Bottom CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
          viewport={{ once: true }}
          className="text-center mt-16"
        >
          <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl p-8 text-white">
            <h3 className="text-2xl font-bold mb-4">
              Ready to Create Amazing AI Art?
            </h3>
            <p className="text-blue-100 mb-6 max-w-2xl mx-auto">
              Download DreamBeesArt now and start generating professional-quality images 
              with the power of AI, all running locally on your machine.
            </p>
            <motion.div
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <button className="bg-white text-blue-600 px-8 py-3 rounded-full font-semibold hover:bg-gray-100 transition-colors">
                <Download className="w-5 h-5 mr-2 inline" />
                Download Free
              </button>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
