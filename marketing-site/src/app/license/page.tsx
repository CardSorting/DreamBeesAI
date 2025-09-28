import type { Metadata } from "next";
import Navigation from "@/components/navigation";
import Footer from "@/components/footer";
import { FileCheck, Copy, Download, Code, Users, Shield } from "lucide-react";

export const metadata: Metadata = {
  title: "Software License - DreamBeesArt",
  description: "Read the complete software license for DreamBeesArt. Understand your rights and restrictions when using our AI image generation software.",
  robots: {
    index: true,
    follow: true,
  },
};

export default function License() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation />
      <main className="pt-16">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          {/* Header */}
          <div className="text-center mb-12">
            <div className="flex items-center justify-center mb-6">
              <div className="w-16 h-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-2xl flex items-center justify-center">
                <FileCheck className="w-8 h-8 text-white" />
              </div>
            </div>
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              Software License
            </h1>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              DreamBeesArt End User License Agreement (EULA)
            </p>
            <div className="mt-6 text-sm text-gray-500">
              Version 1.0 - Last updated: {new Date().toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}
            </div>
          </div>

          {/* Content */}
          <div className="bg-white rounded-2xl shadow-lg p-8 space-y-8">
            
            {/* License Overview */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Shield className="w-6 h-6 mr-3 text-green-500" />
                License Overview
              </h2>
              <div className="bg-green-50 border border-green-200 rounded-lg p-6 mb-4">
                <p className="text-green-800 font-medium mb-2">
                  🎯 Free for Personal and Commercial Use
                </p>
                <p className="text-green-700">
                  DreamBeesArt is licensed under a proprietary license that allows free use for both personal and commercial purposes with certain restrictions.
                </p>
              </div>
              <p className="text-gray-700 leading-relaxed">
                This End User License Agreement (&quot;EULA&quot;) is a legal agreement between you (either an individual or a single entity) and DreamBeesArt for the DreamBeesArt software product, which includes computer software and may include associated media, printed materials, and &quot;online&quot; or electronic documentation (&quot;Software&quot;).
              </p>
            </section>

            {/* Grant of License */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Download className="w-6 h-6 mr-3 text-blue-500" />
                Grant of License
              </h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Personal Use License</h3>
                  <p className="text-gray-700 mb-2">
                    DreamBeesArt grants you a non-exclusive, non-transferable license to:
                  </p>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Install and use the Software on your personal computer(s)</li>
                    <li>• Generate images for personal projects and enjoyment</li>
                    <li>• Create artwork for non-commercial purposes</li>
                    <li>• Use the Software for educational and learning purposes</li>
                  </ul>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Commercial Use License</h3>
                  <p className="text-gray-700 mb-2">
                    You may also use the Software for commercial purposes, including:
                  </p>
                  <ul className="text-gray-700 space-y-1">
                    <li>• Creating images for client projects</li>
                    <li>• Generating artwork for commercial products</li>
                    <li>• Using in professional creative workflows</li>
                    <li>• Selling or licensing images created with the Software</li>
                  </ul>
                </div>
              </div>
            </section>

            {/* Restrictions */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Code className="w-6 h-6 mr-3 text-red-500" />
                License Restrictions
              </h2>
              <div className="bg-red-50 border border-red-200 rounded-lg p-6">
                <p className="text-red-800 font-medium mb-2">
                  You may NOT:
                </p>
                <ul className="text-red-700 space-y-1">
                  <li>• Distribute, sublicense, or resell the Software</li>
                  <li>• Reverse engineer, decompile, or disassemble the Software</li>
                  <li>• Remove or modify any copyright notices or labels</li>
                  <li>• Create derivative works based on the Software</li>
                  <li>• Use the Software to create illegal or harmful content</li>
                  <li>• Install the Software on more than 3 devices simultaneously</li>
                  <li>• Use the Software in violation of any applicable laws</li>
                </ul>
              </div>
            </section>

            {/* Third-Party Components */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Users className="w-6 h-6 mr-3 text-purple-500" />
                Third-Party Components
              </h2>
              <p className="text-gray-700 mb-4">
                DreamBeesArt includes third-party AI models and libraries. These components are subject to their own licenses:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <h3 className="text-lg font-medium text-gray-900 mb-3">Included Models and Licenses:</h3>
                <ul className="text-gray-700 space-y-2">
                  <li>• <strong>Stable Diffusion Models:</strong> CreativeML Open RAIL-M License</li>
                  <li>• <strong>LoRA Models:</strong> Various licenses (check individual model documentation)</li>
                  <li>• <strong>Open Source Libraries:</strong> MIT, Apache 2.0, and other open source licenses</li>
                </ul>
                <p className="text-gray-600 mt-4 text-sm">
                  You are responsible for complying with all applicable third-party licenses. 
                  Please review the documentation for each model before use.
                </p>
              </div>
            </section>

            {/* Content Ownership */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Content Ownership
              </h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Generated Images</h3>
                  <p className="text-gray-700">
                    You retain full ownership and rights to images generated using DreamBeesArt. 
                    You may use, modify, distribute, and commercialize these images as you see fit, 
                    subject to applicable laws and the restrictions outlined in our Terms of Service.
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">Software Ownership</h3>
                  <p className="text-gray-700">
                    DreamBeesArt retains all rights, title, and interest in and to the Software, 
                    including all intellectual property rights. This license does not grant you 
                    ownership of the Software.
                  </p>
                </div>
              </div>
            </section>

            {/* Updates and Support */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Updates and Support
              </h2>
              <p className="text-gray-700 mb-4">
                This license includes:
              </p>
              <ul className="text-gray-700 space-y-2">
                <li>• Free software updates and bug fixes</li>
                <li>• Access to Discord community support</li>
                <li>• Documentation and tutorials</li>
                <li>• New model releases (when available)</li>
              </ul>
              <p className="text-gray-600 mt-4">
                Premium support and additional features may be available through separate agreements.
              </p>
            </section>

            {/* Termination */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                License Termination
              </h2>
              <p className="text-gray-700 mb-4">
                This license is effective until terminated. You may terminate it at any time by:
              </p>
              <ul className="text-gray-700 space-y-1">
                <li>• Uninstalling the Software from your computer</li>
                <li>• Destroying all copies of the Software in your possession</li>
              </ul>
              <p className="text-gray-700 mt-4">
                DreamBeesArt may terminate this license immediately if you fail to comply with any term of this agreement.
              </p>
            </section>

            {/* Warranty Disclaimer */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Warranty Disclaimer
              </h2>
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
                <p className="text-yellow-800 font-medium mb-2">
                  THE SOFTWARE IS PROVIDED &quot;AS IS&quot; WITHOUT WARRANTY OF ANY KIND
                </p>
                <p className="text-yellow-700">
                  DreamBeesArt disclaims all warranties, express or implied, including but not limited to 
                  the implied warranties of merchantability, fitness for a particular purpose, and non-infringement.
                </p>
              </div>
            </section>

            {/* Limitation of Liability */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Limitation of Liability
              </h2>
              <p className="text-gray-700">
                In no event shall DreamBeesArt be liable for any damages whatsoever (including, without limitation, 
                damages for loss of business profits, business interruption, loss of business information, or any 
                other pecuniary loss) arising out of the use of or inability to use the Software, even if DreamBeesArt 
                has been advised of the possibility of such damages.
              </p>
            </section>

            {/* Governing Law */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Governing Law
              </h2>
              <p className="text-gray-700">
                This license shall be governed by and construed in accordance with the laws of the jurisdiction 
                where DreamBeesArt is incorporated, without regard to conflict of law principles.
              </p>
            </section>

            {/* Contact */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4">
                Contact Information
              </h2>
              <p className="text-gray-700 mb-4">
                For questions about this license, please contact us:
              </p>
              <div className="bg-gray-50 rounded-lg p-6">
                <p className="text-gray-700">
                  <strong>Email:</strong> license@dreambeesart.com<br />
                  <strong>Website:</strong> <a href="https://dreambeesart.com" className="text-blue-600 hover:underline">dreambeesart.com</a>
                </p>
              </div>
            </section>

            {/* License Text */}
            <section>
              <h2 className="text-2xl font-semibold text-gray-900 mb-4 flex items-center">
                <Copy className="w-6 h-6 mr-3 text-gray-500" />
                Full License Text
              </h2>
              <div className="bg-gray-900 text-gray-100 rounded-lg p-6 overflow-x-auto">
                <pre className="text-sm leading-relaxed">
{`DREAMBEESART END USER LICENSE AGREEMENT

Copyright (c) 2024 DreamBeesArt. All rights reserved.

1. GRANT OF LICENSE
   DreamBeesArt grants you a non-exclusive, non-transferable license to use the 
   DreamBeesArt software for personal and commercial purposes, subject to the 
   restrictions set forth in this agreement.

2. RESTRICTIONS
   You may not:
   - Distribute, sublicense, or resell the software
   - Reverse engineer, decompile, or disassemble the software
   - Remove or modify copyright notices
   - Create derivative works
   - Use for illegal or harmful purposes

3. OWNERSHIP
   DreamBeesArt retains all rights, title, and interest in the software.
   You retain ownership of images generated using the software.

4. TERMINATION
   This license is effective until terminated by you or DreamBeesArt.

5. DISCLAIMER
   THE SOFTWARE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND.

6. LIMITATION OF LIABILITY
   DreamBeesArt shall not be liable for any damages arising from use of the software.

By using DreamBeesArt, you agree to be bound by the terms of this license.`}
                </pre>
              </div>
            </section>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  );
}
