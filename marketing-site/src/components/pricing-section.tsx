"use client";

import { motion } from "framer-motion";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Check, Download, Star, Zap, Crown } from "lucide-react";

const plans = [
  {
    name: "Free",
    price: "$0",
    period: "forever",
    description: "Perfect for getting started with AI art generation",
    badge: "Free Forever",
    badgeColor: "bg-green-100 text-green-800",
    features: [
      "Basic image generation",
      "SD1.5 model included",
      "Up to 512x512 resolution",
      "Local processing",
      "Basic controls",
      "Desktop app access",
      "Community support"
    ],
    cta: "Download Now",
    ctaVariant: "outline" as const,
    popular: false
  },
  {
    name: "Pro",
    price: "$29",
    period: "one-time",
    description: "For professionals who need advanced features and models",
    badge: "Most Popular",
    badgeColor: "bg-blue-100 text-blue-800",
    features: [
      "All Free features",
      "SDXL & V-prediction models",
      "Up to 1024x1024 resolution",
      "Advanced parameter controls",
      "LoRA model support",
      "Real-time streaming",
      "Session persistence",
      "Basic API access",
      "Priority support",
      "Commercial license"
    ],
    cta: "Upgrade to Pro",
    ctaVariant: "default" as const,
    popular: true
  },
  {
    name: "Enterprise",
    price: "Custom",
    period: "contact us",
    description: "For teams and organizations with specific requirements",
    badge: "Enterprise",
    badgeColor: "bg-purple-100 text-purple-800",
    features: [
      "All Pro features",
      "Full OpenAI-Compatible API",
      "Unlimited API requests",
      "Custom model training",
      "White-label options",
      "Dedicated support",
      "Custom integrations",
      "Volume licensing",
      "Training & consultation",
      "SLA guarantee"
    ],
    cta: "Contact Sales",
    ctaVariant: "outline" as const,
    popular: false
  }
];

const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.2
    }
  }
};

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.6
    }
  }
};

export default function PricingSection() {
  return (
    <section id="pricing" className="py-24 bg-gradient-to-b from-white to-slate-50">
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
            <Star className="w-4 h-4 mr-2" />
            Simple Pricing
          </Badge>
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
            Choose Your
            <span className="block bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Creative Journey
            </span>
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Start free and upgrade when you need more power. All plans include 
            local processing and complete privacy.
          </p>
        </motion.div>

        {/* Pricing cards */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto"
        >
          {plans.map((plan, index) => (
            <motion.div key={index} variants={itemVariants}>
              <Card className={`relative h-full ${
                plan.popular 
                  ? 'border-2 border-blue-500 shadow-2xl scale-105' 
                  : 'border shadow-lg'
              } hover:shadow-xl transition-all duration-300`}>
                {plan.popular && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <Badge className="bg-blue-600 text-white px-4 py-1">
                      <Crown className="w-4 h-4 mr-1" />
                      Most Popular
                    </Badge>
                  </div>
                )}
                
                <CardHeader className="text-center pb-8">
                  <div className="flex items-center justify-center mb-4">
                    <Badge className={plan.badgeColor}>
                      {plan.badge}
                    </Badge>
                  </div>
                  <CardTitle className="text-2xl font-bold text-gray-900">
                    {plan.name}
                  </CardTitle>
                  <div className="mt-4">
                    <span className="text-4xl font-bold text-gray-900">
                      {plan.price}
                    </span>
                    <span className="text-gray-600 ml-2">
                      {plan.period}
                    </span>
                  </div>
                  <CardDescription className="text-gray-600 mt-4">
                    {plan.description}
                  </CardDescription>
                </CardHeader>

                <CardContent className="space-y-6">
                  <ul className="space-y-4">
                    {plan.features.map((feature, featureIndex) => (
                      <li key={featureIndex} className="flex items-start">
                        <Check className="w-5 h-5 text-green-500 mr-3 mt-0.5 flex-shrink-0" />
                        <span className="text-gray-700">{feature}</span>
                      </li>
                    ))}
                  </ul>

                  <div className="pt-6">
                    <Button 
                      className={`w-full ${
                        plan.popular 
                          ? 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700' 
                          : ''
                      }`}
                      variant={plan.ctaVariant}
                      size="lg"
                    >
                      {plan.name === "Free" && <Download className="w-4 h-4 mr-2" />}
                      {plan.name === "Pro" && <Zap className="w-4 h-4 mr-2" />}
                      {plan.name === "Enterprise" && <Star className="w-4 h-4 mr-2" />}
                      {plan.cta}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </motion.div>

        {/* FAQ or additional info */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.3 }}
          viewport={{ once: true }}
          className="text-center mt-16"
        >
          <div className="bg-white rounded-2xl p-8 shadow-lg max-w-4xl mx-auto">
            <h3 className="text-2xl font-bold text-gray-900 mb-4">
              Why Choose DreamBeesArt?
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8 text-left">
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">🔒 Complete Privacy</h4>
                <p className="text-gray-600 text-sm">
                  All processing happens on your device. No data leaves your computer.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">⚡ Lightning Fast</h4>
                <p className="text-gray-600 text-sm">
                  Optimized for speed with GPU acceleration and efficient models.
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-2">🎨 Professional Quality</h4>
                <p className="text-gray-600 text-sm">
                  Generate high-resolution images suitable for commercial use.
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
