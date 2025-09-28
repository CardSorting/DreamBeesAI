import type { Metadata } from "next";
import Navigation from "@/components/navigation";
import Footer from "@/components/footer";
import { Cookie, Settings, Eye, Shield, Database, Globe } from "lucide-react";

export const metadata: Metadata = {
  title: "Cookie Policy - DreamBeesArt",
  description: "Learn about how DreamBeesArt uses cookies and similar technologies. Understand your choices and control your privacy preferences.",
  robots: {
    index: true,
    follow: true,
  },
};

export default function CookiePolicy() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="pt-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          {/* Header */}
          <div className="text-center mb-12">
            <div className="flex items-center justify-center mb-6">
              <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl flex items-center justify-center">
                <Cookie className="w-8 h-8 text-white" />
              </div>
            </div>
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              Cookie Policy
            </h1>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Learn about how DreamBeesArt uses cookies and similar technologies to enhance your experience.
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
                What Are Cookies?
              </h2>
              <p className="text-gray-700 leading-relaxed mb-4">
                Cookies are small text files that are stored on your device when you visit our website. 
                They help us provide you with a better experience by remembering your preferences and 
                understanding how you use our site.
              </p>
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                <p className="text-blue-800 font-medium mb-2">
                  🍪 Cookies help us improve your experience
                </p>
                <p className="text-blue-700">
                  We use cookies responsibly and only for legitimate purposes to enhance functionality and analyze usage patterns.
                </p>
              </div>
            </section>

            {/* Types of Cookies */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Settings className="w-6 h-6 mr-3 text-green-500" />
                Types of Cookies We Use
              </h2>
              <div className="space-y-6">
                <div className="border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-900 mb-3 flex items-center">
                    <Shield className="w-5 h-5 mr-2 text-green-500" />
                    Essential Cookies
                  </h3>
                  <p className="text-gray-700 mb-3">
                    These cookies are necessary for the website to function properly and cannot be disabled.
                  </p>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Session management and security</li>
                    <li>• User authentication</li>
                    <li>• Form submission and validation</li>
                    <li>• Basic website functionality</li>
                  </ul>
                  <div className="mt-3">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      Required
                    </span>
                  </div>
                </div>

                <div className="border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-900 mb-3 flex items-center">
                    <Database className="w-5 h-5 mr-2 text-blue-500" />
                    Analytics Cookies
                  </h3>
                  <p className="text-gray-700 mb-3">
                    These cookies help us understand how visitors interact with our website.
                  </p>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Page views and user behavior</li>
                    <li>• Popular content and features</li>
                    <li>• Website performance metrics</li>
                    <li>• Error tracking and debugging</li>
                  </ul>
                  <div className="mt-3">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      Optional
                    </span>
                  </div>
                </div>

                <div className="border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-medium text-gray-900 mb-3 flex items-center">
                    <Globe className="w-5 h-5 mr-2 text-purple-500" />
                    Preference Cookies
                  </h3>
                  <p className="text-gray-700 mb-3">
                    These cookies remember your choices and preferences to personalize your experience.
                  </p>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Language and region settings</li>
                    <li>• Theme preferences (dark/light mode)</li>
                    <li>• Customized content display</li>
                    <li>• User interface preferences</li>
                  </ul>
                  <div className="mt-3">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                      Optional
                    </span>
                  </div>
                </div>
              </div>
            </section>

            {/* Third-Party Cookies */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Third-Party Cookies
              </h2>
              <p className="text-gray-700 mb-4">
                We may use third-party services that set their own cookies. These services help us provide 
                better functionality and analyze our website performance:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <h3 className="text-lg font-medium text-gray-900 mb-3">Services We Use:</h3>
                <ul className="text-gray-700 space-y-2">
                  <li>• <strong>Google Analytics:</strong> Website analytics and user behavior tracking</li>
                  <li>• <strong>Cloudflare:</strong> Security and performance optimization</li>
                  <li>• <strong>Social Media Platforms:</strong> Social sharing and integration features</li>
                  <li>• <strong>CDN Services:</strong> Content delivery and caching</li>
                </ul>
                <p className="text-gray-600 mt-4 text-sm">
                  Each third-party service has its own privacy policy and cookie practices. 
                  We recommend reviewing their policies for more information.
                </p>
              </div>
            </section>

            {/* Cookie Management */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Managing Your Cookie Preferences
              </h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Browser Settings</h3>
                  <p className="text-gray-700 mb-3">
                    You can control cookies through your browser settings. Most browsers allow you to:
                  </p>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Block all cookies</li>
                    <li>• Block third-party cookies only</li>
                    <li>• Delete existing cookies</li>
                    <li>• Set preferences for specific websites</li>
                  </ul>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Cookie Consent Banner</h3>
                  <p className="text-gray-700">
                    When you first visit our website, you&apos;ll see a cookie consent banner where you can 
                    choose which types of cookies to accept. You can change your preferences at any time 
                    by clicking the cookie settings link in our footer.
                  </p>
                </div>
              </div>
            </section>

            {/* Impact of Disabling Cookies */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Impact of Disabling Cookies
              </h2>
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                <p className="text-yellow-800 font-medium mb-2">
                  ⚠️ Disabling cookies may affect website functionality
                </p>
                <p className="text-yellow-700 mb-3">
                  If you choose to disable cookies, some features of our website may not work properly:
                </p>
                <ul className="text-yellow-700 space-y-1">
                  <li>• You may need to log in repeatedly</li>
                  <li>• Your preferences won&apos;t be saved</li>
                  <li>• Some interactive features may not work</li>
                  <li>• We can&apos;t provide personalized content</li>
                </ul>
              </div>
            </section>

            {/* Local Storage */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Local Storage and Similar Technologies
              </h2>
              <p className="text-gray-700 mb-4">
                In addition to cookies, we may use other technologies to store information on your device:
              </p>
              <ul className="text-gray-700 space-y-2">
                <li>• <strong>Local Storage:</strong> Stores data locally in your browser for faster loading</li>
                <li>• <strong>Session Storage:</strong> Temporary storage that&apos;s cleared when you close your browser</li>
                <li>• <strong>Web Beacons:</strong> Small images used to track page views and email opens</li>
                <li>• <strong>Pixel Tags:</strong> Similar to web beacons, used for tracking and analytics</li>
              </ul>
            </section>

            {/* Data Retention */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Data Retention
              </h2>
              <p className="text-gray-700 mb-4">
                Different types of cookies have different lifespans:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <ul className="text-gray-700 space-y-2">
                  <li>• <strong>Session Cookies:</strong> Deleted when you close your browser</li>
                  <li>• <strong>Persistent Cookies:</strong> Remain for a set period (typically 30 days to 2 years)</li>
                  <li>• <strong>Analytics Data:</strong> Aggregated and anonymized, retained for up to 26 months</li>
                  <li>• <strong>Preference Data:</strong> Stored until you clear your browser data or change preferences</li>
                </ul>
              </div>
            </section>

            {/* Updates to Policy */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Updates to This Policy
              </h2>
              <p className="text-gray-700">
                We may update this Cookie Policy from time to time to reflect changes in our practices 
                or for other operational, legal, or regulatory reasons. We will notify you of any 
                significant changes by posting the updated policy on our website and updating the 
                &quot;Last updated&quot; date.
              </p>
            </section>

            {/* Contact */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Contact Us
              </h2>
              <p className="text-gray-700 mb-4">
                If you have any questions about our use of cookies or this Cookie Policy, please contact us:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <p className="text-gray-700">
                  <strong>Email:</strong> privacy@dreambeesart.com<br />
                  <strong>Website:</strong> <a href="https://dreambeesart.com" className="text-blue-600 hover:underline">dreambeesart.com</a>
                </p>
              </div>
            </section>

            {/* Cookie Settings */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Cookie Settings
              </h2>
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                <p className="text-blue-800 font-medium mb-2">
                  🛠️ Manage Your Cookie Preferences
                </p>
                <p className="text-blue-700 mb-4">
                  You can update your cookie preferences at any time using the settings below:
                </p>
                <div className="space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium text-gray-900">Essential Cookies</h4>
                      <p className="text-sm text-gray-600">Required for basic website functionality</p>
                    </div>
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                      Always Active
                    </span>
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium text-gray-900">Analytics Cookies</h4>
                      <p className="text-sm text-gray-600">Help us understand website usage</p>
                    </div>
                    <button className="inline-flex items-center px-3 py-1.5 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50">
                      Manage
                    </button>
                  </div>
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-medium text-gray-900">Preference Cookies</h4>
                      <p className="text-sm text-gray-600">Remember your settings and preferences</p>
                    </div>
                    <button className="inline-flex items-center px-3 py-1.5 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50">
                      Manage
                    </button>
                  </div>
                </div>
              </div>
            </section>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
