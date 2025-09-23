import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import { Palette, Zap, Settings, BarChart3, ArrowRight, Sparkles } from 'lucide-react'

const features = [
  {
    name: 'AI Image Generation',
    description: 'Generate stunning images using state-of-the-art Stable Diffusion models',
    icon: Palette,
    href: '/generate',
    color: 'from-blue-500 to-purple-600',
  },
  {
    name: 'Model Management',
    description: 'Switch between SD1.5, SDXL, and V-prediction models seamlessly',
    icon: Settings,
    href: '/models',
    color: 'from-green-500 to-blue-600',
  },
  {
    name: 'Image Enhancement',
    description: 'Upscale and enhance images with advanced AI-powered waifu2x',
    icon: BarChart3,
    href: '/enhance',
    color: 'from-purple-500 to-pink-600',
  },
  {
    name: 'Real-time Streaming',
    description: 'Watch your images being generated in real-time with progress updates',
    icon: Zap,
    href: '/generate',
    color: 'from-orange-500 to-red-600',
  },
]

const stats = [
  { name: 'Models Available', value: '5+' },
  { name: 'Architectures', value: 'SD1.5, SDXL, V-pred' },
  { name: 'Enhancement Methods', value: '4' },
  { name: 'Generation Speed', value: '< 30s' },
]

export default function HomePage() {
  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <div className="text-center">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <h1 className="text-4xl font-bold tracking-tight text-gray-900 sm:text-6xl">
            Welcome to{' '}
            <span className="text-gradient">DreamFast</span>
          </h1>
          <p className="mt-6 text-lg leading-8 text-gray-600 max-w-3xl mx-auto">
            Generate stunning AI artwork with our high-performance Stable Diffusion pipeline. 
            Create, enhance, and explore the possibilities of AI-generated imagery.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mt-10 flex items-center justify-center gap-x-6"
        >
          <Link
            to="/generate"
            className="btn-primary btn-lg group"
          >
            Start Generating
            <ArrowRight className="ml-2 h-5 w-5 group-hover:translate-x-1 transition-transform" />
          </Link>
          <Link
            to="/models"
            className="btn-outline btn-lg"
          >
            Browse Models
          </Link>
        </motion.div>
      </div>

      {/* Stats */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.4 }}
        className="grid grid-cols-2 gap-8 sm:grid-cols-4"
      >
        {stats.map((stat) => (
          <div key={stat.name} className="text-center">
            <div className="text-3xl font-bold text-primary-600">{stat.value}</div>
            <div className="text-sm text-gray-600">{stat.name}</div>
          </div>
        ))}
      </motion.div>

      {/* Features */}
      <div className="grid grid-cols-1 gap-8 sm:grid-cols-2 lg:grid-cols-4">
        {features.map((feature, index) => (
          <motion.div
            key={feature.name}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.1 * index }}
          >
            <Link
              to={feature.href}
              className="card hover:shadow-lg transition-all duration-200 group block"
            >
              <div className="card-body text-center">
                <div className={`inline-flex items-center justify-center w-12 h-12 rounded-lg bg-gradient-to-r ${feature.color} mb-4`}>
                  <feature.icon className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2 group-hover:text-primary-600 transition-colors">
                  {feature.name}
                </h3>
                <p className="text-sm text-gray-600">
                  {feature.description}
                </p>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>

      {/* Quick Start */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.6 }}
        className="card"
      >
        <div className="card-header">
          <h2 className="text-xl font-semibold text-gray-900 flex items-center">
            <Sparkles className="h-5 w-5 text-primary-600 mr-2" />
            Quick Start Guide
          </h2>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-primary-100 text-primary-600 font-semibold text-sm mb-3">
                1
              </div>
              <h3 className="font-medium text-gray-900 mb-2">Choose a Model</h3>
              <p className="text-sm text-gray-600">
                Select from our collection of optimized Stable Diffusion models
              </p>
            </div>
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-primary-100 text-primary-600 font-semibold text-sm mb-3">
                2
              </div>
              <h3 className="font-medium text-gray-900 mb-2">Write Your Prompt</h3>
              <p className="text-sm text-gray-600">
                Describe the image you want to generate in natural language
              </p>
            </div>
            <div className="text-center">
              <div className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-primary-100 text-primary-600 font-semibold text-sm mb-3">
                3
              </div>
              <h3 className="font-medium text-gray-900 mb-2">Generate & Enhance</h3>
              <p className="text-sm text-gray-600">
                Watch your image come to life and enhance it with AI upscaling
              </p>
            </div>
          </div>
        </div>
        <div className="card-footer">
          <Link
            to="/generate"
            className="btn-primary w-full sm:w-auto"
          >
            Start Creating Now
          </Link>
        </div>
      </motion.div>

      {/* CTA */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.8 }}
        className="text-center bg-gradient-to-r from-primary-600 to-secondary-600 rounded-xl p-8 text-white"
      >
        <h2 className="text-2xl font-bold mb-4">Ready to Create?</h2>
        <p className="text-primary-100 mb-6 max-w-2xl mx-auto">
          Join thousands of artists and creators using DreamFast to bring their imagination to life
        </p>
        <Link
          to="/generate"
          className="btn bg-white text-primary-600 hover:bg-gray-100"
        >
          Generate Your First Image
        </Link>
      </motion.div>
    </div>
  )
}
