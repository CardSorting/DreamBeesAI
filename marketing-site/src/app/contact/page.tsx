"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Mail, 
  MessageCircle, 
  Phone, 
  MapPin, 
  Clock, 
  Send,
  CheckCircle,
  AlertCircle,
  Users,
  Zap,
  Shield,
  Heart
} from "lucide-react";
import { useState } from "react";

const contactMethods = [
  {
    title: "Email Support",
    description: "Get detailed help via email. Perfect for complex issues or detailed questions.",
    icon: Mail,
    contact: "support@dreambeesart.com",
    responseTime: "Within 24 hours",
    availability: "24/7",
    color: "from-blue-500 to-blue-600"
  },
  {
    title: "Live Chat",
    description: "Chat with our support team in real-time for immediate assistance.",
    icon: MessageCircle,
    contact: "Available on website",
    responseTime: "Usually within minutes",
    availability: "Mon-Fri, 9AM-6PM EST",
    color: "from-green-500 to-green-600"
  },
  {
    title: "Discord Community",
    description: "Get help from our community of users and experts on Discord.",
    icon: Users,
    contact: "discord.gg/HUszB2Sppd",
    responseTime: "Usually within hours",
    availability: "24/7",
    color: "from-purple-500 to-purple-600"
  },
  {
    title: "Phone Support",
    description: "Speak directly with our technical support team.",
    icon: Phone,
    contact: "+1 (555) 123-4567",
    responseTime: "Immediate",
    availability: "Mon-Fri, 9AM-5PM EST",
    color: "from-orange-500 to-orange-600"
  }
];

const supportCategories = [
  {
    title: "Technical Support",
    description: "Issues with installation, performance, or software bugs",
    icon: Zap,
    examples: ["Installation problems", "Performance issues", "Software crashes", "Model loading errors"]
  },
  {
    title: "Account & Billing",
    description: "Questions about your account, subscription, or payments",
    icon: Shield,
    examples: ["Account access", "Billing questions", "Subscription changes", "Refund requests"]
  },
  {
    title: "Feature Requests",
    description: "Suggest new features or improvements for DreamBeesArt",
    icon: Heart,
    examples: ["New model requests", "UI improvements", "New tools", "Integration requests"]
  },
  {
    title: "Partnership & Business",
    description: "Business inquiries, partnerships, and enterprise solutions",
    icon: Users,
    examples: ["Enterprise licensing", "Partnership opportunities", "Custom solutions", "Bulk licensing"]
  }
];

const faqItems = [
  {
    question: "How quickly will I receive a response?",
    answer: "Response times vary by contact method: Live chat (minutes), Email (within 24 hours), Discord community (usually within hours), Phone (immediate during business hours)."
  },
  {
    question: "What information should I include in my support request?",
    answer: "Please include your operating system, DreamBeesArt version, error messages (if any), steps to reproduce the issue, and any relevant screenshots or log files."
  },
  {
    question: "Do you offer phone support?",
    answer: "Yes, we offer phone support Monday through Friday, 9 AM to 5 PM EST. For urgent technical issues, phone support provides the fastest resolution."
  },
  {
    question: "Can I get help with custom model training?",
    answer: "While we don't provide custom model training services, our Discord community has extensive resources and our support team can guide you to the right documentation and tools."
  }
];

export default function ContactPage() {
  const [formData, setFormData] = useState({
    name: "",
    email: "",
    category: "",
    subject: "",
    message: "",
    priority: "normal"
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitStatus, setSubmitStatus] = useState<"idle" | "success" | "error">("idle");

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    
    // Simulate form submission
    await new Promise(resolve => setTimeout(resolve, 2000));
    
    setIsSubmitting(false);
    setSubmitStatus("success");
    
    // Reset form after 3 seconds
    setTimeout(() => {
      setSubmitStatus("idle");
      setFormData({
        name: "",
        email: "",
        category: "",
        subject: "",
        message: "",
        priority: "normal"
      });
    }, 3000);
  };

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
                <Mail className="w-7 h-7 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900">Contact Us</h1>
            </div>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-8">
              We&apos;re here to help! Get in touch with our support team for assistance, 
              feedback, or any questions about DreamBeesArt.
            </p>
            <div className="flex flex-wrap justify-center gap-4">
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Clock className="w-3 h-3 mr-1" />
                24/7 Support Available
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Zap className="w-3 h-3 mr-1" />
                Fast Response Times
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Users className="w-3 h-3 mr-1" />
                Expert Team
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Contact Methods */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Get in Touch</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {contactMethods.map((method, index) => (
              <motion.div
                key={index}
                whileHover={{ scale: 1.02 }}
                className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <div className={`w-12 h-12 bg-gradient-to-r ${method.color} rounded-xl flex items-center justify-center mb-4`}>
                  <method.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="font-bold text-gray-900 mb-2">{method.title}</h3>
                <p className="text-gray-600 text-sm mb-4">{method.description}</p>
                <div className="space-y-2">
                  <div className="text-sm font-semibold text-gray-900">{method.contact}</div>
                  <div className="text-xs text-gray-500">
                    <div>Response: {method.responseTime}</div>
                    <div>Available: {method.availability}</div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
          {/* Contact Form */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, delay: 0.4 }}
            className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100"
          >
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Send us a Message</h2>
            
            {submitStatus === "success" && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-6 p-4 bg-green-50 border border-green-200 rounded-lg flex items-center"
              >
                <CheckCircle className="w-5 h-5 text-green-600 mr-3" />
                <span className="text-green-800">Message sent successfully! We&apos;ll get back to you soon.</span>
              </motion.div>
            )}

            {submitStatus === "error" && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-center"
              >
                <AlertCircle className="w-5 h-5 text-red-600 mr-3" />
                <span className="text-red-800">There was an error sending your message. Please try again.</span>
              </motion.div>
            )}

            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-2">
                    Full Name *
                  </label>
                  <input
                    type="text"
                    id="name"
                    name="name"
                    value={formData.name}
                    onChange={handleInputChange}
                    required
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="Your full name"
                  />
                </div>
                <div>
                  <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-2">
                    Email Address *
                  </label>
                  <input
                    type="email"
                    id="email"
                    name="email"
                    value={formData.email}
                    onChange={handleInputChange}
                    required
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    placeholder="your@email.com"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="category" className="block text-sm font-medium text-gray-700 mb-2">
                    Category *
                  </label>
                  <select
                    id="category"
                    name="category"
                    value={formData.category}
                    onChange={handleInputChange}
                    required
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="">Select a category</option>
                    <option value="technical">Technical Support</option>
                    <option value="billing">Account & Billing</option>
                    <option value="feature">Feature Request</option>
                    <option value="business">Partnership & Business</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="priority" className="block text-sm font-medium text-gray-700 mb-2">
                    Priority
                  </label>
                  <select
                    id="priority"
                    name="priority"
                    value={formData.priority}
                    onChange={handleInputChange}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  >
                    <option value="low">Low</option>
                    <option value="normal">Normal</option>
                    <option value="high">High</option>
                    <option value="urgent">Urgent</option>
                  </select>
                </div>
              </div>

              <div>
                <label htmlFor="subject" className="block text-sm font-medium text-gray-700 mb-2">
                  Subject *
                </label>
                <input
                  type="text"
                  id="subject"
                  name="subject"
                  value={formData.subject}
                  onChange={handleInputChange}
                  required
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Brief description of your inquiry"
                />
              </div>

              <div>
                <label htmlFor="message" className="block text-sm font-medium text-gray-700 mb-2">
                  Message *
                </label>
                <textarea
                  id="message"
                  name="message"
                  value={formData.message}
                  onChange={handleInputChange}
                  required
                  rows={6}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                  placeholder="Please provide as much detail as possible about your inquiry..."
                />
              </div>

              <Button
                type="submit"
                disabled={isSubmitting}
                className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3"
              >
                {isSubmitting ? (
                  <div className="flex items-center">
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Sending...
                  </div>
                ) : (
                  <div className="flex items-center">
                    <Send className="w-4 h-4 mr-2" />
                    Send Message
                  </div>
                )}
              </Button>
            </form>
          </motion.div>

          {/* Support Categories & FAQ */}
          <div className="space-y-8">
            {/* Support Categories */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6, delay: 0.6 }}
              className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100"
            >
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Support Categories</h2>
              <div className="space-y-6">
                {supportCategories.map((category, index) => (
                  <div key={index} className="border-l-4 border-blue-500 pl-4">
                    <div className="flex items-center mb-2">
                      <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center mr-3">
                        <category.icon className="w-4 h-4 text-blue-600" />
                      </div>
                      <h3 className="font-semibold text-gray-900">{category.title}</h3>
                    </div>
                    <p className="text-gray-600 text-sm mb-2">{category.description}</p>
                    <div className="flex flex-wrap gap-2">
                      {category.examples.map((example, exampleIndex) => (
                        <Badge key={exampleIndex} variant="outline" className="text-xs">
                          {example}
                        </Badge>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>

            {/* FAQ */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6, delay: 0.8 }}
              className="bg-white rounded-2xl p-8 shadow-lg border border-gray-100"
            >
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Frequently Asked Questions</h2>
              <div className="space-y-4">
                {faqItems.map((faq, index) => (
                  <div key={index} className="border-b border-gray-100 pb-4 last:border-b-0">
                    <h3 className="font-semibold text-gray-900 mb-2">{faq.question}</h3>
                    <p className="text-gray-600 text-sm">{faq.answer}</p>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>
        </div>

        {/* Office Information */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mt-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl p-12 text-white text-center"
        >
          <h2 className="text-3xl font-bold mb-4">Our Office</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-4xl mx-auto">
            <div className="flex items-center justify-center">
              <MapPin className="w-6 h-6 mr-3" />
              <div>
                <div className="font-semibold">Location</div>
                <div className="text-sm opacity-90">San Francisco, CA</div>
              </div>
            </div>
            <div className="flex items-center justify-center">
              <Clock className="w-6 h-6 mr-3" />
              <div>
                <div className="font-semibold">Business Hours</div>
                <div className="text-sm opacity-90">Mon-Fri, 9AM-6PM EST</div>
              </div>
            </div>
            <div className="flex items-center justify-center">
              <Users className="w-6 h-6 mr-3" />
              <div>
                <div className="font-semibold">Support Team</div>
                <div className="text-sm opacity-90">15+ Experts</div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
