"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Users, 
  MessageCircle, 
  Heart, 
  Star, 
  Share2, 
  Download,
  ArrowRight,
  Calendar,
  Zap,
  Palette,
  Camera,
  Code,
  BookOpen
} from "lucide-react";
import Image from "next/image";

const communityStats = [
  { label: "Active Members", value: "12,500+", icon: Users },
  { label: "Images Created", value: "2.3M+", icon: Camera },
  { label: "Models Shared", value: "850+", icon: Download },
  { label: "Tutorials", value: "150+", icon: BookOpen }
];

const communitySections = [
  {
    title: "Discord Server",
    description: "Join our vibrant Discord community for real-time discussions, help, and sharing",
    icon: MessageCircle,
    members: "8,500+ members",
    activity: "Very Active",
    features: [
      "Real-time chat and voice channels",
      "Daily art showcases",
      "Live help from experts",
      "Model sharing and reviews"
    ],
    href: "https://discord.gg/HUszB2Sppd",
    color: "from-indigo-500 to-purple-500"
  },
  {
    title: "Reddit Community",
    description: "Share your creations and get feedback from fellow artists on r/DreamBeesArt",
    icon: Share2,
    members: "4,200+ members",
    activity: "Active",
    features: [
      "Weekly art challenges",
      "Tips and tutorials",
      "Model recommendations",
      "Showcase your best work"
    ],
    href: "https://www.reddit.com/r/DreamBeesArt/",
    color: "from-orange-500 to-red-500"
  },
  {
    title: "GitHub Community",
    description: "Contribute to the project, report issues, and collaborate on improvements",
    icon: Code,
    members: "1,800+ contributors",
    activity: "Active",
    features: [
      "Open source contributions",
      "Bug reports and feature requests",
      "Plugin development",
      "Documentation improvements"
    ],
    href: "#github",
    color: "from-gray-600 to-gray-800"
  },
  {
    title: "Art Gallery",
    description: "Browse and share amazing AI-generated artwork from our community",
    icon: Palette,
    members: "15,000+ artworks",
    activity: "Growing",
    features: [
      "Curated art collections",
      "Artist spotlights",
      "Monthly competitions",
      "Download high-res images"
    ],
    href: "#gallery",
    color: "from-pink-500 to-rose-500"
  }
];

const featuredArtists = [
  {
    name: "Sarah Chen",
    username: "@sarah_ai_art",
    followers: "12.5K",
    specialty: "Fantasy Art",
    avatar: "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiM2MzY2RjEiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+",
    recentWork: "Epic fantasy landscapes with dragons and castles",
    badges: ["Top Contributor", "Model Creator"]
  },
  {
    name: "Marcus Rodriguez",
    username: "@marcus_digital",
    followers: "8.9K",
    specialty: "Portrait Art",
    avatar: "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiMxMEI5ODEiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+",
    recentWork: "Hyperrealistic portraits with emotional depth",
    badges: ["Tutorial Creator", "Community Helper"]
  },
  {
    name: "Elena Volkov",
    username: "@elena_creates",
    followers: "15.2K",
    specialty: "Abstract Art",
    avatar: "data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQiIGhlaWdodD0iNjQiIHZpZXdCb3g9IjAgMCA2NCA2NCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPGNpcmNsZSBjeD0iMzIiIGN5PSIzMiIgcj0iMzIiIGZpbGw9IiNFQzQ4OTkiLz4KPHN2ZyB4PSIxNiIgeT0iMTYiIHdpZHRoPSIzMiIgaGVpZ2h0PSIzMiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIj4KPHBhdGggZD0iTTEyIDEyQzE0LjIwOTEgMTIgMTYgMTAuMjA5MSAxNiA4QzE2IDUuNzkwODYgMTQuMjA5MSA0IDEyIDRDOS43OTA4NiA0IDggNS43OTA4NiA4IDhDOCAxMC4yMDkxIDkuNzkwODYgMTIgMTIgMTJaIiBmaWxsPSJ3aGl0ZSIvPgo8cGF0aCBkPSJNMTIgMTRDOC42ODYyOSAxNCA2IDE2LjY4NjMgNiAyMEgxOEMxOCAxNi42ODYzIDE1LjMxMzcgMTQgMTIgMTRaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4KPC9zdmc+",
    recentWork: "Colorful abstract compositions and digital art",
    badges: ["Art Director", "Mentor"]
  }
];

const upcomingEvents = [
  {
    title: "Weekly Art Challenge: Space Exploration",
    date: "Dec 15, 2024",
    time: "2:00 PM EST",
    type: "Challenge",
    participants: "150+",
    prize: "Featured in Gallery"
  },
  {
    title: "Live Q&A with Core Developers",
    date: "Dec 18, 2024",
    time: "7:00 PM EST",
    type: "Q&A",
    participants: "500+",
    prize: "Direct feedback"
  },
  {
    title: "Model Training Workshop",
    date: "Dec 22, 2024",
    time: "3:00 PM EST",
    type: "Workshop",
    participants: "80+",
    prize: "Custom model"
  }
];

const communityGuidelines = [
  {
    title: "Be Respectful",
    description: "Treat all community members with kindness and respect. No harassment, hate speech, or discrimination.",
    icon: Heart
  },
  {
    title: "Share Quality Content",
    description: "Post high-quality images and helpful content. Use appropriate tags and descriptions.",
    icon: Star
  },
  {
    title: "Help Others",
    description: "Share your knowledge and help newcomers. Answer questions and provide constructive feedback.",
    icon: Users
  },
  {
    title: "Follow Guidelines",
    description: "Respect copyright, avoid NSFW content in public spaces, and follow platform-specific rules.",
    icon: BookOpen
  }
];

export default function CommunityPage() {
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
                <Users className="w-7 h-7 text-white" />
              </div>
              <h1 className="text-4xl md:text-5xl font-bold text-gray-900">Community</h1>
            </div>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-8">
              Join thousands of artists, creators, and AI enthusiasts in our vibrant community. 
              Share your work, learn from others, and help shape the future of AI art.
            </p>
            
            {/* Community Stats */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-6 max-w-4xl mx-auto">
              {communityStats.map((stat, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: 0.2 + index * 0.1 }}
                  className="text-center"
                >
                  <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center mx-auto mb-3">
                    <stat.icon className="w-6 h-6 text-blue-600" />
                  </div>
                  <div className="text-2xl font-bold text-gray-900">{stat.value}</div>
                  <div className="text-sm text-gray-600">{stat.label}</div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Community Platforms */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Join Our Communities</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {communitySections.map((section, index) => (
              <motion.a
                key={index}
                href={section.href}
                target="_blank"
                rel="noopener noreferrer"
                whileHover={{ scale: 1.02 }}
                className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <div className="flex items-start justify-between mb-6">
                  <div className={`w-16 h-16 bg-gradient-to-r ${section.color} rounded-2xl flex items-center justify-center`}>
                    <section.icon className="w-8 h-8 text-white" />
                  </div>
                  <div className="text-right">
                    <Badge variant="outline" className="mb-2">
                      {section.activity}
                    </Badge>
                    <div className="text-sm text-gray-600">{section.members}</div>
                  </div>
                </div>
                
                <h3 className="text-xl font-bold text-gray-900 mb-3">{section.title}</h3>
                <p className="text-gray-600 mb-6">{section.description}</p>
                
                <div className="space-y-2 mb-6">
                  {section.features.map((feature, featureIndex) => (
                    <div key={featureIndex} className="flex items-center text-sm text-gray-600">
                      <div className="w-1.5 h-1.5 bg-blue-500 rounded-full mr-3"></div>
                      {feature}
                    </div>
                  ))}
                </div>
                
                <div className="flex items-center text-blue-600 font-semibold">
                  Join Now
                  <ArrowRight className="w-4 h-4 ml-2" />
                </div>
              </motion.a>
            ))}
          </div>
        </motion.div>

        {/* Featured Artists */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Featured Artists</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {featuredArtists.map((artist, index) => (
              <motion.div
                key={index}
                whileHover={{ scale: 1.02 }}
                className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <div className="flex items-center mb-4">
                  <Image
                    src={artist.avatar}
                    alt={artist.name}
                    width={64}
                    height={64}
                    className="w-16 h-16 rounded-full object-cover mr-4"
                  />
                  <div>
                    <h3 className="font-bold text-gray-900">{artist.name}</h3>
                    <p className="text-sm text-gray-600">{artist.username}</p>
                    <p className="text-sm text-blue-600">{artist.followers} followers</p>
                  </div>
                </div>
                
                <div className="mb-4">
                  <Badge variant="outline" className="mb-2">
                    {artist.specialty}
                  </Badge>
                  <p className="text-sm text-gray-600">{artist.recentWork}</p>
                </div>
                
                <div className="flex flex-wrap gap-2">
                  {artist.badges.map((badge, badgeIndex) => (
                    <Badge key={badgeIndex} variant="secondary" className="text-xs">
                      {badge}
                    </Badge>
                  ))}
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Upcoming Events */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Upcoming Events</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {upcomingEvents.map((event, index) => (
              <motion.div
                key={index}
                whileHover={{ scale: 1.02 }}
                className="bg-white rounded-xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 border border-gray-100"
              >
                <div className="flex items-center justify-between mb-4">
                  <Badge variant="outline">
                    {event.type}
                  </Badge>
                  <div className="flex items-center text-sm text-gray-500">
                    <Users className="w-4 h-4 mr-1" />
                    {event.participants}
                  </div>
                </div>
                
                <h3 className="font-bold text-gray-900 mb-2">{event.title}</h3>
                
                <div className="space-y-2 mb-4">
                  <div className="flex items-center text-sm text-gray-600">
                    <Calendar className="w-4 h-4 mr-2" />
                    {event.date}
                  </div>
                  <div className="flex items-center text-sm text-gray-600">
                    <Zap className="w-4 h-4 mr-2" />
                    {event.time}
                  </div>
                </div>
                
                <div className="text-sm text-blue-600 font-semibold">
                  Prize: {event.prize}
                </div>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Community Guidelines */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">Community Guidelines</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {communityGuidelines.map((guideline, index) => (
              <motion.div
                key={index}
                className="bg-white rounded-xl p-6 shadow-lg border border-gray-100"
              >
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-4">
                    <guideline.icon className="w-5 h-5 text-blue-600" />
                  </div>
                  <h3 className="font-bold text-gray-900">{guideline.title}</h3>
                </div>
                <p className="text-gray-600">{guideline.description}</p>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Join CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="text-center bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Ready to Join Our Community?</h2>
          <p className="text-xl mb-8 opacity-90">
            Connect with fellow artists, share your creations, and be part of the AI art revolution.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-blue-600 hover:bg-gray-100"
              onClick={() => window.open('https://discord.gg/HUszB2Sppd', '_blank')}
            >
              <MessageCircle className="w-5 h-5 mr-2" />
              Join Discord
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-blue-600"
              onClick={() => window.open('https://www.reddit.com/r/DreamBeesArt/', '_blank')}
            >
              <Share2 className="w-5 h-5 mr-2" />
              Follow on Reddit
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
