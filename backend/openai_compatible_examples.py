#!/usr/bin/env python3
"""
OpenAI-Compatible API Examples for DreamBeesArt
============================================

This file demonstrates how to use DreamBeesArt's OpenAI-compatible API endpoints
for image generation. The API follows OpenAI's design patterns and can be used
as a drop-in replacement for OpenAI's image generation API.

Features:
- OpenAI-compatible request/response format
- Multiple model support (SDXL, SD1.5)
- LoRA model integration
- Session-based authentication
- Rate limiting headers
- Comprehensive error handling
"""

import asyncio
import aiohttp
import json
import time
from typing import Dict, Any, Optional, List
from pathlib import Path

class DreamBeesArtClient:
    """OpenAI-compatible client for DreamBeesArt API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def create_image(
        self,
        model: str,
        prompt: str,
        n: int = 1,
        size: str = "1024x1024",
        response_format: str = "b64_json",
        quality: str = "standard",
        style: Optional[str] = None,
        user: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create images using OpenAI-compatible API format.
        
        Args:
            model: The model to use for image generation
            prompt: A text description of the desired image(s)
            n: The number of images to generate (1-10)
            size: The size of the generated images
            response_format: The format in which images are returned
            quality: The quality of the generated images
            style: The style of the generated images
            user: A unique identifier representing your end-user
            **kwargs: Additional DreamBeesArt-specific parameters
        
        Returns:
            OpenAI-compatible response with generated images
        """
        if not self.session:
            raise RuntimeError("Client not initialized. Use async context manager.")
        
        # Prepare request payload
        payload = {
            "model": model,
            "prompt": prompt,
            "n": n,
            "size": size,
            "response_format": response_format,
            "quality": quality,
        }
        
        # Add optional parameters
        if style:
            payload["style"] = style
        if user:
            payload["user"] = user
        
        # Add DreamBeesArt-specific parameters
        for key, value in kwargs.items():
            if value is not None:
                payload[key] = value
        
        # Make API request
        url = f"{self.base_url}/v1/images/generations"
        headers = {
            "Content-Type": "application/json",
        }
        
        try:
            async with self.session.post(url, json=payload, headers=headers) as response:
                # Check for rate limiting
                if response.status == 429:
                    retry_after = int(response.headers.get('Retry-After', 60))
                    print(f"Rate limited. Retrying after {retry_after} seconds...")
                    await asyncio.sleep(retry_after)
                    return await self.create_image(
                        model, prompt, n, size, response_format, quality, style, user, **kwargs
                    )
                
                # Parse response
                response_data = await response.json()
                
                if response.status != 200:
                    error_info = response_data.get('error', {})
                    raise Exception(f"API Error: {error_info.get('message', 'Unknown error')}")
                
                return response_data
                
        except aiohttp.ClientError as e:
            raise Exception(f"Network error: {str(e)}")
    
    async def get_models(self) -> Dict[str, Any]:
        """Get list of available models."""
        if not self.session:
            raise RuntimeError("Client not initialized. Use async context manager.")
        
        url = f"{self.base_url}/models"
        async with self.session.get(url) as response:
            return await response.json()
    
    async def get_health(self) -> Dict[str, Any]:
        """Get API health status."""
        if not self.session:
            raise RuntimeError("Client not initialized. Use async context manager.")
        
        url = f"{self.base_url}/health"
        async with self.session.get(url) as response:
            return await response.json()

# Example usage functions
async def basic_image_generation():
    """Basic image generation example."""
    print("🎨 Basic Image Generation Example")
    print("=" * 50)
    
    async with DreamBeesArtClient() as client:
        try:
            # Generate a simple image
            response = await client.create_image(
                model="dreambeesart-sdxl-1.0",
                prompt="A beautiful sunset over mountains with a lake in the foreground",
                size="1024x1024",
                response_format="b64_json"
            )
            
            print(f"✅ Generated {len(response['data'])} image(s)")
            print(f"📅 Created at: {time.ctime(response['created'])}")
            
            for i, image_data in enumerate(response['data']):
                print(f"🖼️  Image {i+1}: {image_data.get('url', 'Base64 data')}")
                if 'revised_prompt' in image_data:
                    print(f"📝 Revised prompt: {image_data['revised_prompt']}")
            
            if 'usage' in response:
                print(f"📊 Usage: {response['usage']}")
            
        except Exception as e:
            print(f"❌ Error: {e}")

async def advanced_image_generation():
    """Advanced image generation with custom parameters."""
    print("\n🚀 Advanced Image Generation Example")
    print("=" * 50)
    
    async with DreamBeesArtClient() as client:
        try:
            # Generate with custom parameters
            response = await client.create_image(
                model="dreambeesart-sdxl-1.0",
                prompt="A majestic dragon flying over a medieval castle, fantasy art style",
                negative_prompt="blurry, low quality, distorted, ugly",
                n=2,
                size="1024x1024",
                response_format="b64_json",
                quality="hd",
                style="vivid",
                user="example-user-123",
                # DreamBeesArt-specific parameters
                num_inference_steps=30,
                guidance_scale=8.0,
                seed=42,
                scheduler="DPM++ 2M",
                lora_scale=1.2
            )
            
            print(f"✅ Generated {len(response['data'])} image(s)")
            print(f"📅 Created at: {time.ctime(response['created'])}")
            
            for i, image_data in enumerate(response['data']):
                if 'b64_json' in image_data:
                    print(f"🖼️  Image {i+1}: Base64 data ({len(image_data['b64_json'])} characters)")
                if 'revised_prompt' in image_data:
                    print(f"📝 Revised prompt: {image_data['revised_prompt']}")
            
            if 'metadata' in response:
                metadata = response['metadata']
                print(f"⚡ Inference time: {metadata.get('inference_time', 'N/A')}s")
                print(f"🧠 Memory usage: {metadata.get('memory_usage_mb', 'N/A')}MB")
                print(f"🎲 Seed used: {metadata.get('seed_used', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Error: {e}")

async def model_exploration():
    """Explore available models."""
    print("\n🔍 Model Exploration Example")
    print("=" * 50)
    
    async with DreamBeesArtClient() as client:
        try:
            # Get available models
            models_response = await client.get_models()
            
            if models_response.get('success'):
                models = models_response.get('models', {})
                print(f"📋 Found {len(models)} available models:")
                
                for model_name, model_info in models.items():
                    print(f"\n🤖 {model_name}")
                    print(f"   Architecture: {model_info.get('architecture', 'Unknown')}")
                    print(f"   Size: {model_info.get('size_gb', 'Unknown')} GB")
                    print(f"   Recommended resolutions: {model_info.get('recommended_resolutions', [])}")
                
                # Test with different models
                test_models = list(models.keys())[:2]  # Test first 2 models
                
                for model_name in test_models:
                    print(f"\n🧪 Testing model: {model_name}")
                    try:
                        response = await client.create_image(
                            model=model_name,
                            prompt="A simple test image",
                            size="512x512",
                            response_format="b64_json"
                        )
                        print(f"✅ {model_name} working correctly")
                    except Exception as e:
                        print(f"❌ {model_name} failed: {e}")
            
        except Exception as e:
            print(f"❌ Error: {e}")

async def error_handling_example():
    """Demonstrate error handling."""
    print("\n⚠️  Error Handling Example")
    print("=" * 50)
    
    async with DreamBeesArtClient() as client:
        # Test invalid model
        try:
            await client.create_image(
                model="invalid-model",
                prompt="This should fail",
                size="1024x1024"
            )
        except Exception as e:
            print(f"✅ Caught expected error for invalid model: {e}")
        
        # Test invalid size
        try:
            await client.create_image(
                model="dreambeesart-sdxl-1.0",
                prompt="This should fail",
                size="999x999"
            )
        except Exception as e:
            print(f"✅ Caught expected error for invalid size: {e}")
        
        # Test empty prompt
        try:
            await client.create_image(
                model="dreambeesart-sdxl-1.0",
                prompt="",
                size="1024x1024"
            )
        except Exception as e:
            print(f"✅ Caught expected error for empty prompt: {e}")

async def batch_generation_example():
    """Generate multiple images in batch."""
    print("\n📦 Batch Generation Example")
    print("=" * 50)
    
    prompts = [
        "A serene mountain landscape at dawn",
        "A bustling city street at night",
        "A peaceful forest with sunlight filtering through trees",
        "A futuristic space station orbiting a planet"
    ]
    
    async with DreamBeesArtClient() as client:
        tasks = []
        
        for i, prompt in enumerate(prompts):
            task = client.create_image(
                model="dreambeesart-sdxl-1.0",
                prompt=prompt,
                size="1024x1024",
                response_format="b64_json",
                user=f"batch-user-{i}"
            )
            tasks.append(task)
        
        try:
            # Generate all images concurrently
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            successful = 0
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    print(f"❌ Image {i+1} failed: {result}")
                else:
                    print(f"✅ Image {i+1} generated: {result['data'][0].get('url', 'Base64 data')}")
                    successful += 1
            
            print(f"\n📊 Batch complete: {successful}/{len(prompts)} images generated successfully")
            
        except Exception as e:
            print(f"❌ Batch generation failed: {e}")

async def main():
    """Run all examples."""
    print("🌟 DreamBeesArt OpenAI-Compatible API Examples")
    print("=" * 60)
    
    # Check API health first
    async with DreamBeesArtClient() as client:
        try:
            health = await client.get_health()
            print(f"🏥 API Health: {health.get('status', 'Unknown')}")
            if health.get('pipeline_loaded'):
                print(f"🤖 Current model: {health.get('current_model', 'Unknown')}")
            print()
        except Exception as e:
            print(f"❌ API health check failed: {e}")
            print("Make sure DreamBeesArt API is running on http://localhost:8000")
            return
    
    # Run examples
    await basic_image_generation()
    await advanced_image_generation()
    await model_exploration()
    await error_handling_example()
    await batch_generation_example()
    
    print("\n🎉 All examples completed!")

if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())
