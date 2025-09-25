#!/usr/bin/env python3
"""
DreamBeesArt FastAPI Backend - Example Usage
=========================================

This script demonstrates how to use the DreamBeesArt Diffusion FastAPI backend.
It includes examples for all major endpoints and features.
"""

import asyncio
import base64
import json
import time
from pathlib import Path
from typing import Dict, Any

import aiohttp
import asyncio

# Configuration
API_BASE_URL = "http://localhost:8000"
TIMEOUT = 300  # 5 minutes timeout for image generation

class DreamBeesArtAPIClient:
    """Client for interacting with the DreamBeesArt API."""
    
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=TIMEOUT))
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request to the API."""
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with self.session.request(method, url, **kwargs) as response:
                if response.status >= 400:
                    error_text = await response.text()
                    raise Exception(f"HTTP {response.status}: {error_text}")
                
                if response.content_type == 'application/json':
                    return await response.json()
                else:
                    return {"text": await response.text()}
        except Exception as e:
            print(f"❌ Request failed: {e}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check API health."""
        return await self._request("GET", "/health")
    
    async def list_models(self) -> Dict[str, Any]:
        """List all available models."""
        return await self._request("GET", "/models")
    
    async def get_model_info(self, model_name: str) -> Dict[str, Any]:
        """Get information about a specific model."""
        return await self._request("GET", f"/models/{model_name}")
    
    async def switch_model(self, model_name: str) -> Dict[str, Any]:
        """Switch to a different model."""
        return await self._request("POST", "/models/switch", 
                                 json={"model_name": model_name})
    
    async def load_model(self, model_name: str = None) -> Dict[str, Any]:
        """Load a model."""
        return await self._request("POST", "/models/load", 
                                 json={"model_name": model_name} if model_name else {})
    
    async def generate_image(self, **kwargs) -> Dict[str, Any]:
        """Generate an image."""
        return await self._request("POST", "/generate", json=kwargs)
    
    async def enhance_image(self, image_data: str, **kwargs) -> Dict[str, Any]:
        """Enhance an image with waifu2x."""
        return await self._request("POST", "/enhance", 
                                 json={"image_data": image_data, **kwargs})
    
    async def get_status(self) -> Dict[str, Any]:
        """Get system status."""
        return await self._request("GET", "/status")
    
    async def cleanup(self) -> Dict[str, Any]:
        """Clean up resources."""
        return await self._request("POST", "/cleanup")

def save_image_from_base64(base64_data: str, filename: str):
    """Save base64 image data to file."""
    image_data = base64.b64decode(base64_data)
    with open(filename, 'wb') as f:
        f.write(image_data)
    print(f"💾 Image saved to: {filename}")

async def example_basic_generation():
    """Example: Basic image generation."""
    print("\n🎨 Example 1: Basic Image Generation")
    print("=" * 50)
    
    async with DreamBeesArtAPIClient() as client:
        # Generate a simple image
        result = await client.generate_image(
            prompt="a beautiful landscape with mountains and a lake, digital art",
            width=512,
            height=512,
            num_inference_steps=20,
            guidance_scale=7.0,
            seed=42,
            return_metadata=True
        )
        
        if result["success"]:
            print(f"✅ Image generated successfully!")
            print(f"⏱️  Generation time: {result['metadata']['total_time']:.2f}s")
            print(f"🎲 Seed used: {result['metadata']['seed_used']}")
            
            # Save the image
            save_image_from_base64(result["image_data"], "example_basic.png")
        else:
            print(f"❌ Generation failed: {result['error']}")

async def example_model_switching():
    """Example: Model switching and management."""
    print("\n🔄 Example 2: Model Management")
    print("=" * 50)
    
    async with DreamBeesArtAPIClient() as client:
        # List available models
        models = await client.list_models()
        print(f"📦 Available models: {list(models['models'].keys())}")
        
        # Get detailed info about a model
        if models['models']:
            model_name = list(models['models'].keys())[0]
            model_info = await client.get_model_info(model_name)
            print(f"📋 Model info for {model_name}:")
            print(f"   Architecture: {model_info['architecture']}")
            print(f"   Size: {model_info['size_gb']:.2f} GB")
            print(f"   Recommended CFG: {model_info['recommended_cfg']['default']}")
            
            # Switch to this model
            switch_result = await client.switch_model(model_name)
            print(f"🔄 Model switch result: {switch_result['success']}")
            
            # Load the model
            load_result = await client.load_model(model_name)
            print(f"📥 Model load result: {load_result['success']}")

async def example_advanced_generation():
    """Example: Advanced generation with different parameters."""
    print("\n⚙️  Example 3: Advanced Generation")
    print("=" * 50)
    
    async with DreamBeesArtAPIClient() as client:
        # Generate with custom parameters
        result = await client.generate_image(
            prompt="a cyberpunk cityscape at night, neon lights, futuristic buildings, digital art",
            negative_prompt="blurry, low quality, distorted",
            width=768,
            height=768,
            num_inference_steps=30,
            guidance_scale=8.5,
            scheduler="Euler a",
            enable_waifu2x=True,
            waifu2x_scale=2.0,
            waifu2x_method="noise_scale",
            return_metadata=True
        )
        
        if result["success"]:
            print(f"✅ Advanced generation completed!")
            metadata = result['metadata']
            print(f"⏱️  Total time: {metadata['total_time']:.2f}s")
            print(f"🎨 Inference time: {metadata['inference_time']:.2f}s")
            print(f"✨ Waifu2x time: {metadata['waifu2x_time']:.2f}s")
            print(f"💾 Memory usage: {metadata['memory_usage_mb']:.2f}MB")
            
            # Check waifu2x enhancement
            if metadata.get('waifu2x_enhancement'):
                enhancement = metadata['waifu2x_enhancement']
                if enhancement.get('enhancement_applied'):
                    print(f"🎯 Waifu2x enhancement: {enhancement.get('method')}")
                else:
                    print(f"⚠️  Waifu2x enhancement failed: {enhancement.get('reason')}")
            
            save_image_from_base64(result["image_data"], "example_advanced.png")
        else:
            print(f"❌ Advanced generation failed: {result['error']}")

async def example_image_enhancement():
    """Example: Standalone image enhancement."""
    print("\n✨ Example 4: Image Enhancement")
    print("=" * 50)
    
    async with DreamBeesArtAPIClient() as client:
        # First generate a small image
        result = await client.generate_image(
            prompt="a cute cat, simple drawing",
            width=256,
            height=256,
            num_inference_steps=15,
            return_metadata=False
        )
        
        if result["success"]:
            print("✅ Generated base image for enhancement")
            
            # Enhance the image
            enhanced = await client.enhance_image(
                image_data=result["image_data"],
                method="noise_scale",
                noise_level=1,
                scale=2.0,
                style="art"
            )
            
            if enhanced["success"]:
                print("✅ Image enhancement completed!")
                metadata = enhanced["metadata"]
                print(f"⏱️  Enhancement time: {metadata['processing_time']:.2f}s")
                print(f"🎯 Method: {metadata['method']}")
                
                save_image_from_base64(enhanced["image_data"], "example_enhanced.png")
            else:
                print(f"❌ Enhancement failed: {enhanced['error']}")
        else:
            print(f"❌ Base image generation failed: {result['error']}")

async def example_system_monitoring():
    """Example: System monitoring and status."""
    print("\n📊 Example 5: System Monitoring")
    print("=" * 50)
    
    async with DreamBeesArtAPIClient() as client:
        # Health check
        health = await client.health_check()
        print(f"🏥 Health status: {health['status']}")
        print(f"📱 Device: {health['device']}")
        print(f"💾 Memory usage: {health['memory_usage_mb']:.2f}MB")
        print(f"⏱️  Uptime: {health['uptime_seconds']:.1f}s")
        
        # Detailed status
        status = await client.get_status()
        print(f"\n📋 Detailed Status:")
        print(f"   Pipeline loaded: {status['pipeline_loaded']}")
        print(f"   Current model: {status['current_model']}")
        print(f"   Available models: {len(status['available_models'])}")
        print(f"   Waifu2x enabled: {status['waifu2x_enabled']}")
        print(f"   Waifu2x processor: {status['waifu2x_processor_type']}")

async def example_error_handling():
    """Example: Error handling."""
    print("\n🚨 Example 6: Error Handling")
    print("=" * 50)
    
    async with DreamBeesArtAPIClient() as client:
        # Try to generate with invalid parameters
        try:
            result = await client.generate_image(
                prompt="",  # Empty prompt should fail
                width=1000,  # Invalid width
                height=1000,  # Invalid height
                num_inference_steps=0,  # Invalid steps
                guidance_scale=0  # Invalid CFG
            )
            print(f"Result: {result}")
        except Exception as e:
            print(f"✅ Caught expected error: {e}")
        
        # Try to switch to non-existent model
        try:
            result = await client.switch_model("NonExistentModel")
            print(f"Unexpected success: {result}")
        except Exception as e:
            print(f"✅ Caught expected error: {e}")

async def main():
    """Run all examples."""
    print("🚀 DreamBeesArt FastAPI Backend - Example Usage")
    print("=" * 60)
    
    # Check if server is running
    try:
        async with DreamBeesArtAPIClient() as client:
            await client.health_check()
            print("✅ Server is running and healthy!")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("💡 Make sure the FastAPI server is running:")
        print("   python start_fastapi.py")
        return
    
    # Run examples
    examples = [
        example_basic_generation,
        example_model_switching,
        example_advanced_generation,
        example_image_enhancement,
        example_system_monitoring,
        example_error_handling
    ]
    
    for i, example in enumerate(examples, 1):
        try:
            await example()
            print(f"✅ Example {i} completed successfully")
        except Exception as e:
            print(f"❌ Example {i} failed: {e}")
        
        # Small delay between examples
        await asyncio.sleep(1)
    
    print("\n🎉 All examples completed!")
    print("📁 Check the generated images in the current directory")

if __name__ == "__main__":
    asyncio.run(main())
