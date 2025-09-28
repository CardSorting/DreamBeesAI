import type { Metadata } from "next";
import Navigation from "@/components/navigation";
import Footer from "@/components/footer";
import { FileText, Scale, AlertTriangle, Shield, Users, Gavel } from "lucide-react";

export const metadata: Metadata = {
  title: "Terms of Service - DreamBeesArt",
  description: "Read the terms and conditions for using DreamBeesArt. Understand your rights and responsibilities when using our AI image generation software.",
  robots: {
    index: true,
    follow: true,
  },
};

export default function TermsOfService() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="pt-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          {/* Header */}
          <div className="text-center mb-12">
            <div className="flex items-center justify-center mb-6">
              <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl flex items-center justify-center">
                <FileText className="w-8 h-8 text-white" />
              </div>
            </div>
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              Terms of Service
            </h1>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Please read these terms carefully before using DreamBeesArt. By using our software, you agree to be bound by these terms.
            </p>
            <div className="mt-6 text-sm text-gray-500">
              Last updated: {new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}
            </div>
          </div>

          {/* Content */}
          <div className="bg-white rounded-2xl shadow-lg p-8 space-y-8">
            
            {/* Introduction */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Scale className="w-6 h-6 mr-3 text-blue-500" />
                Agreement to Terms
              </h2>
              <p className="text-gray-700 leading-relaxed">
                These Terms of Service (&quot;Terms&quot;) govern your use of DreamBeesArt software and services 
                provided by DreamBeesArt (&quot;we,&quot; &quot;us,&quot; or &quot;our&quot;). By downloading, installing, or using 
                our software, you agree to be bound by these Terms.
              </p>
            </section>

            {/* License Grant */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Shield className="w-6 h-6 mr-3 text-green-500" />
                License Grant
              </h2>
              <div className="bg-green-50 border border-green-200 rounded-lg p-6 mb-4">
                <p className="text-green-800 font-medium mb-2">
                  🎯 Free to Use with Restrictions
                </p>
                <p className="text-green-700">
                  DreamBeesArt is provided under a limited license that allows personal and commercial use with certain restrictions.
                </p>
              </div>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Permitted Uses</h3>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Personal and commercial image generation</li>
                    <li>• Creating artwork for clients and projects</li>
                    <li>• Educational and research purposes</li>
                    <li>• Integration into your creative workflow</li>
                  </ul>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Restrictions</h3>
                  <ul className="text-gray-700 space-y-1">
                    <li>• No redistribution of the software</li>
                    <li>• No reverse engineering or decompilation</li>
                    <li>• No use for illegal or harmful purposes</li>
                    <li>• No creation of explicit or harmful content</li>
                  </ul>
                </div>
              </div>
            </section>

            {/* User Responsibilities */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Users className="w-6 h-6 mr-3 text-purple-500" />
                User Responsibilities
              </h2>
              <p className="text-gray-700 mb-4">
                As a user of DreamBeesArt, you agree to:
              </p>
              <ul className="text-gray-700 space-y-2">
                <li>• Use the software in compliance with all applicable laws</li>
                <li>• Respect intellectual property rights of others</li>
                <li>• Not create content that is illegal, harmful, or offensive</li>
                <li>• Not attempt to circumvent security measures</li>
                <li>• Provide accurate information when creating accounts</li>
                <li>• Maintain the confidentiality of your account credentials</li>
              </ul>
            </section>

            {/* Prohibited Uses */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <AlertTriangle className="w-6 h-6 mr-3 text-red-500" />
                Prohibited Uses
              </h2>
              <div className="bg-red-50 border border-red-200 rounded-lg p-6">
                <p className="text-red-800 font-medium mb-2">
                  The following uses are strictly prohibited:
                </p>
                <ul className="text-red-700 space-y-1">
                  <li>• Creating explicit, pornographic, or adult content</li>
                  <li>• Generating images of real people without consent</li>
                  <li>• Creating content that promotes violence or hate</li>
                  <li>• Infringing on copyrighted material</li>
                  <li>• Using the software for illegal activities</li>
                  <li>• Attempting to hack or compromise the software</li>
                  <li>• Reselling or redistributing the software</li>
                </ul>
              </div>
            </section>

            {/* Intellectual Property */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Gavel className="w-6 h-6 mr-3 text-blue-500" />
                Intellectual Property
              </h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Our Rights</h3>
                  <p className="text-gray-700">
                    DreamBeesArt and all related trademarks, logos, and intellectual property are owned by us. 
                    The software is protected by copyright and other intellectual property laws.
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Your Generated Content</h3>
                  <p className="text-gray-700">
                    You retain ownership of images you generate using DreamBeesArt. However, you are responsible 
                    for ensuring your use of generated content complies with applicable laws and respects the 
                    rights of others.
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Third-Party Models</h3>
                  <p className="text-gray-700">
                    DreamBeesArt may include third-party AI models. These models are subject to their own 
                    licenses and terms. You are responsible for complying with all applicable model licenses.
                  </p>
                </div>
              </div>
            </section>

            {/* Privacy and Data */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Privacy and Data
              </h2>
              <p className="text-gray-700 mb-4">
                Your privacy is important to us. Our software processes images locally on your device, 
                meaning your content never leaves your computer. For more information, please review our 
                <a href="/privacy" className="text-blue-600 hover:underline"> Privacy Policy</a>.
              </p>
            </section>

            {/* Disclaimers */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Disclaimers
              </h2>
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                <p className="text-yellow-800 font-medium mb-2">
                  Software is provided &quot;as is&quot;
                </p>
                <p className="text-yellow-700 mb-4">
                  DreamBeesArt is provided on an &quot;as is&quot; and &quot;as available&quot; basis. We make no warranties 
                  regarding the software&apos;s performance, reliability, or suitability for your needs.
                </p>
                <ul className="text-yellow-700 space-y-1">
                  <li>• No guarantee of uninterrupted operation</li>
                  <li>• No warranty against bugs or errors</li>
                  <li>• No guarantee of specific results</li>
                  <li>• Use at your own risk</li>
                </ul>
              </div>
            </section>

            {/* Limitation of Liability */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Limitation of Liability
              </h2>
              <p className="text-gray-700">
                To the maximum extent permitted by law, DreamBeesArt shall not be liable for any indirect, 
                incidental, special, consequential, or punitive damages, including but not limited to loss 
                of profits, data, or business opportunities, arising from your use of the software.
              </p>
            </section>

            {/* Termination */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Termination
              </h2>
              <p className="text-gray-700 mb-4">
                We may terminate or suspend your access to DreamBeesArt at any time, with or without notice, 
                for any reason, including violation of these Terms.
              </p>
              <p className="text-gray-700">
                You may stop using the software at any time by uninstalling it from your device.
              </p>
            </section>

            {/* Changes to Terms */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Changes to Terms
              </h2>
              <p className="text-gray-700">
                We reserve the right to modify these Terms at any time. We will notify users of significant 
                changes through our website or software updates. Your continued use of DreamBeesArt after 
                such changes constitutes acceptance of the updated Terms.
              </p>
            </section>

            {/* Governing Law */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Governing Law
              </h2>
              <p className="text-gray-700">
                These Terms shall be governed by and construed in accordance with the laws of the jurisdiction 
                where DreamBeesArt is incorporated, without regard to conflict of law principles.
              </p>
            </section>

            {/* Contact */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Contact Information
              </h2>
              <p className="text-gray-700 mb-4">
                If you have any questions about these Terms of Service, please contact us:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <p className="text-gray-700">
                  <strong>Email:</strong> legal@dreambeesart.com<br />
                  <strong>Website:</strong> <a href="https://dreambeesart.com" className="text-blue-600 hover:underline">dreambeesart.com</a>
                </p>
              </div>
            </section>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
