import type { Metadata } from "next";
import Navigation from "@/components/navigation";
import Footer from "@/components/footer";
import { Shield, Eye, Lock, Database, UserCheck, Globe } from "lucide-react";

export const metadata: Metadata = {
  title: "Privacy Policy - DreamBeesArt",
  description: "Learn how DreamBeesArt protects your privacy and handles your data. 100% local processing means your images never leave your device.",
  robots: {
    index: true,
    follow: true,
  },
};

export default function PrivacyPolicy() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="pt-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          {/* Header */}
          <div className="text-center mb-12">
            <div className="flex items-center justify-center mb-6">
              <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl flex items-center justify-center">
                <Shield className="w-8 h-8 text-white" />
              </div>
            </div>
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              Privacy Policy
            </h1>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Your privacy is our priority. Learn how DreamBeesArt protects your data and ensures complete privacy in AI image generation.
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
                <Eye className="w-6 h-6 mr-3 text-blue-500" />
                Introduction
              </h2>
              <p className="text-gray-700 leading-relaxed">
                DreamBeesArt is committed to protecting your privacy and ensuring the security of your personal information. 
                This Privacy Policy explains how we collect, use, and safeguard your data when you use our AI image generation software.
              </p>
            </section>

            {/* Local Processing */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Lock className="w-6 h-6 mr-3 text-green-500" />
                100% Local Processing
              </h2>
              <div className="bg-green-50 border border-green-200 rounded-lg p-6 mb-4">
                <p className="text-green-800 font-medium mb-2">
                  🎯 Your images never leave your device
                </p>
                <p className="text-green-700">
                  All AI image generation happens locally on your computer. We don&apos;t upload, store, or process your images on our servers.
                </p>
              </div>
              <ul className="text-gray-700 space-y-2">
                <li>• All AI models run entirely on your local machine</li>
                <li>• No internet connection required for image generation</li>
                <li>• Your prompts and generated images remain private</li>
                <li>• No data is transmitted to external servers</li>
              </ul>
            </section>

            {/* Data Collection */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Database className="w-6 h-6 mr-3 text-purple-500" />
                Data We Collect
              </h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Application Usage Data</h3>
                  <p className="text-gray-700">
                    We may collect anonymous usage statistics to improve our software, including:
                  </p>
                  <ul className="text-gray-700 mt-2 space-y-1">
                    <li>• Software version and system information</li>
                    <li>• Feature usage patterns (anonymized)</li>
                    <li>• Performance metrics</li>
                    <li>• Crash reports and error logs</li>
                  </ul>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Account Information (Optional)</h3>
                  <p className="text-gray-700">
                    If you choose to create an account, we collect:
                  </p>
                  <ul className="text-gray-700 mt-2 space-y-1">
                    <li>• Email address (for account management)</li>
                    <li>• Username (for community features)</li>
                    <li>• License information</li>
                  </ul>
                </div>
              </div>
            </section>

            {/* Data Usage */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <UserCheck className="w-6 h-6 mr-3 text-blue-500" />
                How We Use Your Data
              </h2>
              <ul className="text-gray-700 space-y-2">
                <li>• To provide and improve our software functionality</li>
                <li>• To send important updates and security notifications</li>
                <li>• To provide customer support when requested</li>
                <li>• To analyze usage patterns for product development</li>
                <li>• To comply with legal obligations</li>
              </ul>
            </section>

            {/* Data Sharing */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Globe className="w-6 h-6 mr-3 text-red-500" />
                Data Sharing
              </h2>
              <div className="bg-red-50 border border-red-200 rounded-lg p-6">
                <p className="text-red-800 font-medium mb-2">
                  We do NOT share your personal data with third parties
                </p>
                <p className="text-red-700">
                  We never sell, rent, or share your personal information with third parties, except in the following limited circumstances:
                </p>
                <ul className="text-red-700 mt-2 space-y-1">
                  <li>• When required by law or legal process</li>
                  <li>• To protect our rights and prevent fraud</li>
                  <li>• With your explicit consent</li>
                </ul>
              </div>
            </section>

            {/* Data Security */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Data Security
              </h2>
              <p className="text-gray-700 mb-4">
                We implement industry-standard security measures to protect your data:
              </p>
              <ul className="text-gray-700 space-y-2">
                <li>• Encryption of data in transit and at rest</li>
                <li>• Regular security audits and updates</li>
                <li>• Limited access to personal data</li>
                <li>• Secure data centers and infrastructure</li>
              </ul>
            </section>

            {/* Your Rights */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Your Rights
              </h2>
              <p className="text-gray-700 mb-4">
                You have the right to:
              </p>
              <ul className="text-gray-700 space-y-2">
                <li>• Access your personal data</li>
                <li>• Correct inaccurate information</li>
                <li>• Delete your account and data</li>
                <li>• Opt-out of marketing communications</li>
                <li>• Data portability</li>
              </ul>
            </section>

            {/* Cookies */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Cookies and Tracking
              </h2>
              <p className="text-gray-700">
                Our website may use cookies for essential functionality and analytics. 
                You can control cookie preferences through your browser settings. 
                For detailed information, see our <a href="/cookies" className="text-blue-600 hover:underline">Cookie Policy</a>.
              </p>
            </section>

            {/* Children's Privacy */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Children&apos;s Privacy
              </h2>
              <p className="text-gray-700">
                DreamBeesArt is not intended for children under 13. We do not knowingly collect 
                personal information from children under 13. If you believe we have collected 
                such information, please contact us immediately.
              </p>
            </section>

            {/* Changes to Policy */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Changes to This Policy
              </h2>
              <p className="text-gray-700">
                We may update this Privacy Policy from time to time. We will notify you of any 
                significant changes by posting the new policy on our website and updating the 
                &quot;Last updated&quot; date. Your continued use of DreamBeesArt after such changes 
                constitutes acceptance of the updated policy.
              </p>
            </section>

            {/* Contact */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Contact Us
              </h2>
              <p className="text-gray-700 mb-4">
                If you have any questions about this Privacy Policy or our data practices, please contact us:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <p className="text-gray-700">
                  <strong>Email:</strong> privacy@dreambeesart.com<br />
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
