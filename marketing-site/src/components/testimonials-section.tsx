"use client";

import { motion } from "framer-motion";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Star, Quote, Users, Heart, Zap, Shield } from "lucide-react";

const testimonials = [
  {
    name: "Sarah Chen",
    role: "Digital Artist",
    company: "Creative Studio",
    avatar: "SC",
    content: "DreamBeesArt has revolutionized my workflow. The local processing means I can generate hundreds of images without worrying about API limits or privacy. The quality is incredible!",
    rating: 5,
    highlight: "Revolutionized my workflow"
  },
  {
    name: "Marcus Rodriguez",
    role: "Game Developer",
    company: "Indie Games Co.",
    avatar: "MR",
    content: "As a game developer, I need consistent, high-quality assets. DreamBeesArt delivers exactly that. The LoRA support lets me create characters that match my game's style perfectly.",
    rating: 5,
    highlight: "Perfect for game assets"
  },
  {
    name: "Emily Watson",
    role: "Marketing Director",
    company: "Tech Startup",
    avatar: "EW",
    content: "We use DreamBeesArt for all our marketing visuals. The speed and quality are unmatched. Plus, knowing our creative process stays private gives us peace of mind.",
    rating: 5,
    highlight: "Unmatched speed and quality"
  },
  {
    name: "David Kim",
    role: "Freelance Designer",
    company: "Self-Employed",
    avatar: "DK",
    content: "The one-time payment for Pro was the best investment I've made. No monthly subscriptions, no usage limits, just pure creative freedom. The results speak for themselves.",
    rating: 5,
    highlight: "Best investment ever"
  },
  {
    name: "Lisa Thompson",
    role: "Content Creator",
    company: "YouTube Channel",
    avatar: "LT",
    content: "I create thumbnails and social media content daily. DreamBeesArt's real-time streaming lets me see my ideas come to life instantly. It's like having a personal AI artist!",
    rating: 5,
    highlight: "Personal AI artist"
  },
  {
    name: "Alex Johnson",
    role: "Architect",
    company: "Design Firm",
    avatar: "AJ",
    content: "The architectural visualization capabilities are impressive. I can generate concept art and mood boards for client presentations in minutes instead of hours.",
    rating: 5,
    highlight: "Impressive visualization"
  }
];

const stats = [
  {
    icon: Users,
    value: "10,000+",
    label: "Active Users",
    color: "text-blue-500"
  },
  {
    icon: Zap,
    value: "1M+",
    label: "Images Generated",
    color: "text-yellow-500"
  },
  {
    icon: Star,
    value: "4.9/5",
    label: "User Rating",
    color: "text-purple-500"
  },
  {
    icon: Shield,
    value: "100%",
    label: "Privacy Guaranteed",
    color: "text-green-500"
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

export default function TestimonialsSection() {
  return (
    <section id="testimonials" className="py-24 bg-gradient-to-b from-slate-50 to-white">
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
            <Heart className="w-4 h-4 mr-2" />
            Loved by Creators
          </Badge>
          <h2 className="text-4xl md:text-5xl font-bold text-gray-900 mb-6">
            What Our Users
            <span className="block bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              Are Saying
            </span>
          </h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Join thousands of creators, artists, and professionals who trust 
            DreamBeesArt for their AI image generation needs.
          </p>
        </motion.div>

        {/* Stats */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          viewport={{ once: true }}
          className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-16"
        >
          {stats.map((stat, index) => (
            <div key={index} className="text-center">
              <div className={`inline-flex items-center justify-center w-12 h-12 rounded-full bg-gray-100 mb-4 ${stat.color}`}>
                <stat.icon className="w-6 h-6" />
              </div>
              <div className="text-3xl font-bold text-gray-900 mb-2">{stat.value}</div>
              <div className="text-gray-600">{stat.label}</div>
            </div>
          ))}
        </motion.div>

        {/* Testimonials grid */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8"
        >
          {testimonials.map((testimonial, index) => (
            <motion.div key={index} variants={itemVariants}>
              <Card className="h-full hover:shadow-xl transition-all duration-300 border-0 shadow-lg bg-white/80 backdrop-blur-sm flex flex-col">
                <CardContent className="p-6 flex flex-col flex-1">
                  {/* Quote icon */}
                  <div className="flex justify-center mb-4">
                    <Quote className="w-8 h-8 text-blue-500 opacity-50" />
                  </div>

                  {/* Rating */}
                  <div className="flex justify-center mb-4">
                    {[...Array(testimonial.rating)].map((_, i) => (
                      <Star key={i} className="w-4 h-4 text-yellow-400 fill-current" />
                    ))}
                  </div>

                  {/* Content - Fixed height container */}
                  <div className="flex-1 flex flex-col justify-center mb-6 min-h-[120px]">
                    <p className="text-gray-700 leading-relaxed text-center" style={{
                      display: '-webkit-box',
                      WebkitLineClamp: 4,
                      WebkitBoxOrient: 'vertical',
                      overflow: 'hidden'
                    }}>
                      &ldquo;{testimonial.content}&rdquo;
                    </p>
                  </div>

                  {/* Highlight */}
                  <div className="text-center mb-4">
                    <Badge variant="outline" className="text-xs bg-blue-50 text-blue-700 border-blue-200">
                      {testimonial.highlight}
                    </Badge>
                  </div>

                  {/* Author - Always at bottom */}
                  <div className="flex items-center justify-center mt-auto">
                    <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-white font-semibold mr-3">
                      {testimonial.avatar}
                    </div>
                    <div className="text-left">
                      <div className="font-semibold text-gray-900">{testimonial.name}</div>
                      <div className="text-sm text-gray-600">{testimonial.role}</div>
                      <div className="text-xs text-gray-500">{testimonial.company}</div>
                    </div>
                  </div>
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
              Join Thousands of Happy Creators
            </h3>
            <p className="text-blue-100 mb-6 max-w-2xl mx-auto">
              Experience the power of local AI image generation. Download DreamBeesArt 
              and start creating amazing artwork today.
            </p>
            <motion.div
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <button className="bg-white text-blue-600 px-8 py-3 rounded-full font-semibold hover:bg-gray-100 transition-colors">
                <Star className="w-5 h-5 mr-2 inline" />
                Start Creating Now
              </button>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
