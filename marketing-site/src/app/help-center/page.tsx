"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  HelpCircle, 
  Search, 
  MessageCircle, 
  BookOpen, 
  Video, 
  FileText,
  ArrowRight,
  CheckCircle,
  AlertCircle,
  Clock,
  Users,
  Zap,
  Download
} from "lucide-react";
import { useState } from "react";
import Link from "next/link";

const faqCategories = [
  {
    title: "Installation & Setup",
    icon: CheckCircle,
    questions: [
      {
        question: "How do I install DreamBeesArt?",
        answer: "Download the installer from our website and follow the step-by-step installation wizard. The process takes just a few minutes and includes automatic dependency installation."
      },
      {
        question: "What are the system requirements?",
        answer: "DreamBeesArt requires Windows 10/11, macOS 10.15+, or Linux Ubuntu 18.04+. Minimum 8GB RAM, 4GB VRAM, and 10GB free disk space. For optimal performance, we recommend 16GB+ RAM and 8GB+ VRAM."
      },
      {
        question: "Can I run it on older hardware?",
        answer: "Yes, but performance will be limited. We provide CPU-only mode for systems without dedicated GPUs, though generation times will be significantly longer."
      }
    ]
  },
  {
    title: "Model Management",
    icon: BookOpen,
    questions: [
      {
        question: "How do I download AI models?",
        answer: "Use the built-in model manager to browse and download models directly from our curated collection. Models are automatically downloaded to the correct location."
      },
      {
        question: "Can I use my own models?",
        answer: "Absolutely! You can import custom models in .safetensors, .ckpt, or .pt formats. Place them in the models directory and they'll appear in the model selector."
      },
      {
        question: "How much storage do models require?",
        answer: "Model sizes vary from 2GB to 7GB each. We recommend having at least 20GB free space for multiple models and generated images."
      }
    ]
  },
  {
    title: "Generation & Quality",
    icon: Zap,
    questions: [
      {
        question: "How can I improve image quality?",
        answer: "Increase steps (20-50), use higher resolution, adjust CFG scale (7-12), and experiment with different samplers. Higher quality settings take longer but produce better results."
      },
      {
        question: "Why are my images blurry?",
        answer: "This usually indicates insufficient steps or low resolution. Try increasing steps to 30+ and using higher resolution settings. Also check that your model is fully loaded."
      },
      {
        question: "How long does generation take?",
        answer: "Generation time depends on your hardware. On modern GPUs: 10-30 seconds. On CPU: 2-10 minutes. Batch generation of multiple images takes proportionally longer."
      }
    ]
  },
  {
    title: "Troubleshooting",
    icon: AlertCircle,
    questions: [
      {
        question: "The app won't start or crashes",
        answer: "Check system requirements, update graphics drivers, and ensure you have sufficient RAM. Try running as administrator and check Windows Defender isn't blocking the app."
      },
      {
        question: "Out of memory errors",
        answer: "Reduce batch size, lower resolution, or close other applications. For persistent issues, consider upgrading RAM or using CPU mode for smaller models."
      },
      {
        question: "Models won't download",
        answer: "Check internet connection and firewall settings. Ensure you have sufficient disk space. Try downloading models one at a time if batch downloads fail."
      }
    ]
  }
];

const popularArticles = [
  {
    title: "Getting Started: Your First AI Image",
    description: "Complete beginner's guide to creating your first AI-generated artwork",
    category: "Tutorial",
    readTime: "5 min read",
    icon: BookOpen,
    href: "/documentation/video-start"
  },
  {
    title: "Optimizing Performance Settings",
    description: "Learn how to configure DreamBeesArt for your specific hardware",
    category: "Performance",
    readTime: "8 min read",
    icon: Zap,
    href: "/documentation/performance"
  },
  {
    title: "Understanding Prompt Engineering",
    description: "Master the art of writing effective prompts for better results",
    category: "Tips & Tricks",
    readTime: "12 min read",
    icon: FileText,
    href: "/documentation/video-advanced"
  },
  {
    title: "Model Comparison Guide",
    description: "Compare different AI models and choose the best one for your needs",
    category: "Reference",
    readTime: "10 min read",
    icon: BookOpen,
    href: "/documentation/custom-models"
  }
];

const supportOptions = [
  {
    title: "Discord Community",
    description: "Get help from other users and share your creations on Discord",
    icon: Users,
    responseTime: "Usually within hours",
    href: "https://discord.gg/HUszB2Sppd"
  },
  {
    title: "Video Tutorials",
    description: "Watch step-by-step video guides",
    icon: Video,
    responseTime: "Available 24/7",
    href: "/documentation/video-start"
  },
  {
    title: "Troubleshooting Guide",
    description: "Find solutions to common issues",
    icon: AlertCircle,
    responseTime: "Self-service",
    href: "/documentation/video-troubleshoot"
  },
  {
    title: "Contact Support",
    description: "Send us a detailed message and we'll get back to you",
    icon: FileText,
    responseTime: "Within 24 hours",
    href: "/contact"
  }
];

export default function HelpCenterPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [expandedFAQ, setExpandedFAQ] = useState<number | null>(null);

  const toggleFAQ = (index: number) => {
    setExpandedFAQ(expandedFAQ === index ? null : index);
  };

  // Filter FAQ categories and questions based on search query
  const filteredFAQCategories = faqCategories.map(category => ({
    ...category,
    questions: category.questions.filter(faq => 
      faq.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
      faq.answer.toLowerCase().includes(searchQuery.toLowerCase())
    )
  })).filter(category => category.questions.length > 0);

  // Filter popular articles based on search query
  const filteredPopularArticles = popularArticles.filter(article =>
    article.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    article.description.toLowerCase().includes(searchQuery.toLowerCase())
  );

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
                <HelpCircle className="w-7 h-7 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900">Help Center</h1>
            </div>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-8">
              Find answers to common questions, get help with troubleshooting, and learn how to make the most of DreamBeesArt.
            </p>
            
            {/* Search Bar */}
            <div className="max-w-2xl mx-auto">
              <div className="relative">
                <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                <input
                  type="text"
                  placeholder="Search for help articles, FAQs, or topics..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pl-12 pr-4 py-4 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-lg"
                />
              </div>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Popular Articles */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8">
            {searchQuery ? `Search Results (${filteredPopularArticles.length})` : "Popular Articles"}
          </h2>
          {filteredPopularArticles.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {filteredPopularArticles.map((article, index) => (
              <motion.div
                key={index}
                whileHover={{ scale: 1.02 }}
                className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <Link href={article.href} className="block">
                <div className="flex items-start justify-between mb-4">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                    <article.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <Badge variant="outline" className="text-xs">
                    {article.category}
                  </Badge>
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{article.title}</h3>
                <p className="text-gray-600 text-sm mb-3">{article.description}</p>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-gray-500">{article.readTime}</span>
                  <ArrowRight className="w-4 h-4 text-gray-400" />
                </div>
                </Link>
              </motion.div>
              ))}
            </div>
          ) : searchQuery ? (
            <div className="text-center py-12">
              <p className="text-gray-500 text-lg">No articles found matching your search.</p>
            </div>
          ) : null}
        </motion.div>

        {/* FAQ Sections */}
        <div className="space-y-12">
          {filteredFAQCategories.length > 0 ? (
            filteredFAQCategories.map((category, categoryIndex) => (
            <motion.div
              key={categoryIndex}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 + categoryIndex * 0.1 }}
              className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100"
            >
              <div className="flex items-center mb-6">
                <div className="w-12 h-12 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl flex items-center justify-center mr-4">
                  <category.icon className="w-6 h-6 text-white" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900">{category.title}</h2>
              </div>
              
              <div className="space-y-4">
                {category.questions.map((faq, faqIndex) => {
                  const globalIndex = categoryIndex * 10 + faqIndex;
                  const isExpanded = expandedFAQ === globalIndex;
                  
                  return (
                    <div key={faqIndex} className="border border-gray-200 rounded-lg">
                      <button
                        onClick={() => toggleFAQ(globalIndex)}
                        className="w-full p-6 text-left flex items-center justify-between hover:bg-gray-50 transition-colors"
                      >
                        <h3 className="font-semibold text-gray-900 pr-4">{faq.question}</h3>
                        <div className={`transform transition-transform ${isExpanded ? 'rotate-180' : ''}`}>
                          <ArrowRight className="w-5 h-5 text-gray-400" />
                        </div>
                      </button>
                      {isExpanded && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: 'auto' }}
                          exit={{ opacity: 0, height: 0 }}
                          className="px-6 pb-6"
                        >
                          <p className="text-gray-600 leading-relaxed">{faq.answer}</p>
                        </motion.div>
                      )}
                    </div>
                  );
                })}
              </div>
            </motion.div>
            ))
          ) : searchQuery ? (
            <div className="text-center py-12">
              <p className="text-gray-500 text-lg">No FAQ results found matching your search.</p>
            </div>
          ) : null}
        </div>

        {/* Support Options */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mt-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Still Need Help?</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {supportOptions.map((option, index) => (
              <motion.div
                key={index}
                whileHover={{ scale: 1.05 }}
                className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100 text-center"
              >
                {option.href.startsWith('http') ? (
                  <a
                    href={option.href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="block"
                  >
                    <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                      <option.icon className="w-6 h-6 text-blue-600" />
                    </div>
                    <h3 className="font-semibold text-gray-900 mb-2">{option.title}</h3>
                    <p className="text-gray-600 text-sm mb-3">{option.description}</p>
                    <div className="flex items-center justify-center text-xs text-gray-500">
                      <Clock className="w-3 h-3 mr-1" />
                      {option.responseTime}
                    </div>
                  </a>
                ) : (
                  <Link href={option.href} className="block">
                    <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mx-auto mb-4">
                      <option.icon className="w-6 h-6 text-blue-600" />
                    </div>
                    <h3 className="font-semibold text-gray-900 mb-2">{option.title}</h3>
                    <p className="text-gray-600 text-sm mb-3">{option.description}</p>
                    <div className="flex items-center justify-center text-xs text-gray-500">
                      <Clock className="w-3 h-3 mr-1" />
                      {option.responseTime}
                    </div>
                  </Link>
                )}
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Contact CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mt-16 text-center bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Can&apos;t Find What You&apos;re Looking For?</h2>
          <p className="text-xl mb-8 opacity-90">
            Our support team is here to help you succeed with DreamBeesArt.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100"
              asChild
            >
              <Link href="/contact">
                <MessageCircle className="w-5 h-5 mr-2" />
                Contact Support
              </Link>
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-blue-600"
              asChild
            >
              <Link href="/#download">
                <Download className="w-5 h-5 mr-2" />
                Download Now
              </Link>
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
