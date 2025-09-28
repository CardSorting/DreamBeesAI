"use client";

import { motion } from "framer-motion";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  Terminal, 
  CheckCircle, 
  ArrowLeft,
  ExternalLink,
  Code,
  Play,
  Settings,
  Zap,
  FileText,
  Download,
  Upload
} from "lucide-react";
import Link from "next/link";

const scriptingFeatures = [
  {
    feature: "Python API",
    icon: Code,
    description: "Full Python integration for automation and scripting",
    benefits: [
      "Complete programmatic control",
      "Batch processing capabilities",
      "Custom workflow automation",
      "Integration with data science tools"
    ]
  },
  {
    feature: "Command Line Interface",
    icon: Terminal,
    description: "Powerful CLI for server and automation environments",
    benefits: [
      "Server-side automation",
      "Cron job integration",
      "CI/CD pipeline support",
      "Headless operation"
    ]
  },
  {
    feature: "Plugin System",
    icon: Settings,
    description: "Extensible plugin architecture for custom functionality",
    benefits: [
      "Custom model integrations",
      "Workflow extensions",
      "Third-party tool connections",
      "Community contributions"
    ]
  },
  {
    feature: "Configuration Files",
    icon: FileText,
    description: "YAML/JSON configuration for reproducible workflows",
    benefits: [
      "Version-controlled settings",
      "Team collaboration",
      "Environment management",
      "Deployment automation"
    ]
  }
];

const pythonExamples = [
  {
    title: "Basic Image Generation",
    description: "Simple script to generate images from prompts",
    code: `from dreambeesart import DreamBeesArt

# Initialize the client
client = DreamBeesArt()

# Generate an image
result = client.generate(
    prompt="A beautiful sunset over mountains",
    width=1024,
    height=1024,
    steps=50
)

# Save the result
result.save("sunset.png")
print(f"Image saved as: {result.filename}")`
  },
  {
    title: "Batch Processing",
    description: "Process multiple prompts in batch",
    code: `from dreambeesart import DreamBeesArt
import asyncio

async def batch_generate():
    client = DreamBeesArt()
    
    prompts = [
        "A cat sitting on a windowsill",
        "A dog playing in the park",
        "A bird flying over the ocean"
    ]
    
    # Generate all images concurrently
    tasks = [
        client.generate_async(prompt, width=512, height=512)
        for prompt in prompts
    ]
    
    results = await asyncio.gather(*tasks)
    
    # Save all results
    for i, result in enumerate(results):
        result.save(f"batch_image_{i}.png")

# Run the batch generation
asyncio.run(batch_generate())`
  },
  {
    title: "Custom Workflow",
    description: "Advanced workflow with post-processing",
    code: `from dreambeesart import DreamBeesArt
from PIL import Image, ImageFilter
import os

def advanced_workflow():
    client = DreamBeesArt()
    
    # Generate base image
    base_image = client.generate(
        prompt="A futuristic cityscape",
        width=1024,
        height=1024,
        guidance_scale=8.0
    )
    
    # Apply post-processing
    img = Image.open(base_image.filename)
    
    # Apply effects
    img = img.filter(ImageFilter.EDGE_ENHANCE)
    img = img.convert('RGB')
    
    # Save processed image
    processed_path = "processed_cityscape.jpg"
    img.save(processed_path, quality=95)
    
    print(f"Processed image saved: {processed_path}")

advanced_workflow()`
  }
];

const cliCommands = [
  {
    command: "dreambeesart generate",
    description: "Generate images from command line",
    example: `dreambeesart generate \\
  --prompt "A beautiful landscape" \\
  --width 1024 --height 1024 \\
  --steps 50 \\
  --output landscape.png`
  },
  {
    command: "dreambeesart batch",
    description: "Process batch generation from file",
    example: `dreambeesart batch \\
  --input prompts.txt \\
  --output-dir ./generated \\
  --config config.yaml`
  },
  {
    command: "dreambeesart serve",
    description: "Start API server",
    example: `dreambeesart serve \\
  --host 0.0.0.0 \\
  --port 8000 \\
  --workers 4`
  },
  {
    command: "dreambeesart config",
    description: "Manage configuration",
    example: `dreambeesart config \\
  --set model=stable-diffusion-xl \\
  --set gpu=true \\
  --save`
  }
];

const automationExamples = [
  {
    scenario: "Daily Art Generation",
    description: "Generate daily artwork for social media",
    script: `#!/bin/bash
# Daily art generation script

DATE=$(date +%Y-%m-%d)
PROMPT="Daily inspiration: $(shuf -n 1 prompts.txt)"

dreambeesart generate \\
  --prompt "$PROMPT" \\
  --output "daily_art_$DATE.png" \\
  --post-process

# Upload to social media
python upload_to_social.py "daily_art_$DATE.png"`,
    schedule: "0 9 * * *" // Daily at 9 AM
  },
  {
    scenario: "Model Training Pipeline",
    description: "Automated model training and deployment",
    script: `#!/bin/bash
# Model training pipeline

# Download training data
python download_training_data.py --dataset my_dataset

# Train model
dreambeesart train \\
  --data ./training_data \\
  --model stable-diffusion-xl \\
  --output ./models/my_model

# Test model
dreambeesart test-model \\
  --model ./models/my_model \\
  --test-prompts test_prompts.txt

# Deploy if tests pass
if [ $? -eq 0 ]; then
    dreambeesart deploy --model ./models/my_model
fi`,
    schedule: "0 2 * * 0" // Weekly on Sunday at 2 AM
  },
  {
    scenario: "Content Pipeline",
    description: "Automated content generation for marketing",
    script: `#!/bin/bash
# Marketing content pipeline

# Generate product images
for product in $(cat products.txt); do
    dreambeesart generate \\
      --prompt "Professional product photo of $product" \\
      --style commercial \\
      --output "products/$product.png"
done

# Generate social media content
dreambeesart batch \\
  --input social_prompts.txt \\
  --output-dir ./social_content \\
  --style social-media

# Optimize images
python optimize_images.py ./social_content

# Upload to CMS
python upload_to_cms.py ./social_content`,
    schedule: "0 6 * * 1" // Weekly on Monday at 6 AM
  }
];

const configurationExamples = [
  {
    type: "YAML Config",
    description: "Main configuration file",
    example: `# dreambeesart.yaml
defaults:
  model: "stable-diffusion-xl"
  width: 1024
  height: 1024
  steps: 50
  guidance_scale: 7.5

models:
  - name: "portrait-model"
    path: "./models/portrait.safetensors"
    type: "dreambooth"
  
  - name: "landscape-model"
    path: "./models/landscape.safetensors"
    type: "lora"

output:
  format: "png"
  quality: 95
  directory: "./generated"
  naming: "timestamp"

gpu:
  enabled: true
  memory_fraction: 0.8
  precision: "fp16"`
  },
  {
    type: "Batch Config",
    description: "Batch processing configuration",
    example: `# batch_config.yaml
batch:
  size: 10
  concurrent: 2
  
prompts:
  - "A serene mountain landscape"
  - "A bustling city street"
  - "A peaceful forest path"

variations:
  steps: [30, 50, 70]
  guidance_scale: [5.0, 7.5, 10.0]
  
output:
  directory: "./batch_results"
  organize_by: "prompt"`
  }
];

export default function ScriptingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <div className="bg-white border-b">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <div className="flex items-center mb-6">
              <Link href="/documentation">
                <Button variant="ghost" size="sm" className="mr-4">
                  <ArrowLeft className="w-4 h-4 mr-2" />
                  Back to Documentation
                </Button>
              </Link>
            </div>
            
            <div className="flex items-center mb-6">
              <div className="w-12 h-12 bg-gradient-to-r from-green-500 to-emerald-500 rounded-xl flex items-center justify-center mr-4">
                <Terminal className="w-7 h-7 text-white" />
              </div>
              <div>
                <h1 className="text-4xl font-bold text-gray-900">Scripting & Automation</h1>
                <p className="text-xl text-gray-600 mt-2">
                  Automate workflows and integrate with your development pipeline
                </p>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-4">
              <Badge variant="outline" className="border-green-500 text-green-600">
                <Terminal className="w-3 h-3 mr-1" />
                CLI & Scripts
              </Badge>
              <Badge variant="outline" className="border-blue-500 text-blue-600">
                <Code className="w-3 h-3 mr-1" />
                Python API
              </Badge>
              <Badge variant="outline" className="border-purple-500 text-purple-600">
                <Zap className="w-3 h-3 mr-1" />
                Automation
              </Badge>
            </div>
          </motion.div>
        </div>
      </div>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Scripting Features */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Scripting Capabilities</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {scriptingFeatures.map((feature, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-center mb-4">
                  <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center mr-3">
                    <feature.icon className="w-5 h-5 text-green-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900">{feature.feature}</h3>
                </div>
                <p className="text-gray-600 mb-4">{feature.description}</p>
                <ul className="space-y-2">
                  {feature.benefits.map((benefit, benefitIndex) => (
                    <li key={benefitIndex} className="flex items-center text-gray-600">
                      <CheckCircle className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" />
                      {benefit}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Python Examples */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Python Examples</h2>
          <div className="space-y-8">
            {pythonExamples.map((example, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">{example.title}</h3>
                  <p className="text-gray-600">{example.description}</p>
                </div>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                  <code>{example.code}</code>
                </pre>
              </div>
            ))}
          </div>
        </motion.div>

        {/* CLI Commands */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.6 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Command Line Interface</h2>
          <div className="space-y-6">
            {cliCommands.map((cmd, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="mb-4">
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">{cmd.command}</h3>
                  <p className="text-gray-600">{cmd.description}</p>
                </div>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                  <code>{cmd.example}</code>
                </pre>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Automation Examples */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Automation Examples</h2>
          <div className="space-y-8">
            {automationExamples.map((example, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="flex items-start justify-between mb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{example.scenario}</h3>
                    <p className="text-gray-600">{example.description}</p>
                  </div>
                  <Badge variant="outline" className="text-xs">
                    Cron: {example.schedule}
                  </Badge>
                </div>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                  <code>{example.script}</code>
                </pre>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Configuration Examples */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.0 }}
          className="mb-16"
        >
          <h2 className="text-3xl font-bold text-gray-900 mb-8">Configuration Files</h2>
          <div className="space-y-8">
            {configurationExamples.map((config, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-lg border border-gray-100">
                <div className="mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">{config.type}</h3>
                  <p className="text-gray-600">{config.description}</p>
                </div>
                <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                  <code>{config.example}</code>
                </pre>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Scripting Resources CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 1.2 }}
          className="text-center bg-gradient-to-r from-green-500 to-emerald-500 rounded-2xl p-12 text-white"
        >
          <h2 className="text-3xl font-bold mb-4">Start Automating</h2>
          <p className="text-xl mb-8 opacity-90">
            Build powerful automation workflows and integrate DreamBeesArt into your development pipeline.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button 
              variant="secondary" 
              size="lg"
              className="bg-white text-green-600 hover:bg-gray-100"
            >
              <Download className="w-5 h-5 mr-2" />
              Download SDK
            </Button>
            <Button 
              variant="outline" 
              size="lg"
              className="border-white text-white hover:bg-white hover:text-green-600"
            >
              <ExternalLink className="w-5 h-5 mr-2" />
              View Examples
            </Button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
