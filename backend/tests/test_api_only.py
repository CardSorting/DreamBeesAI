#!/usr/bin/env python3
"""
Test script to verify API-only mode works correctly
"""

import asyncio
import aiohttp
import json
import time

async def test_api_only_mode():
    """Test that API-only mode skips gallery saving and database recording."""
    print("🧪 Testing API-only mode...")
    
    # Count images before request
    import os
    gallery_dir = "/Users/bozoegg/Desktop/dreamfast/frontend/public/generated"
    if os.path.exists(gallery_dir):
        images_before = len([f for f in os.listdir(gallery_dir) if f.endswith('.png')])
        print(f"📊 Images in gallery before request: {images_before}")
    else:
        print("❌ Gallery directory not found")
        return
    
    async with aiohttp.ClientSession() as session:
        payload = {
            "model": "GALFreak",
            "prompt": "Test image for API-only mode verification",
            "size": "512x512",
            "response_format": "b64_json"
        }
        
        try:
            print("🚀 Making API request...")
            async with session.post(
                "http://localhost:8000/v1/images/generations",
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    print("✅ API request successful")
                    
                    # Check response structure
                    if "data" in data and len(data["data"]) > 0:
                        image_data = data["data"][0]
                        print(f"📊 Base64 data present: {'b64_json' in image_data}")
                        print(f"📊 Base64 length: {len(image_data.get('b64_json', ''))} characters")
                    
                    # Wait a moment for any background operations
                    print("⏳ Waiting 5 seconds for any background operations...")
                    await asyncio.sleep(5)
                    
                    # Count images after request
                    images_after = len([f for f in os.listdir(gallery_dir) if f.endswith('.png')])
                    print(f"📊 Images in gallery after request: {images_after}")
                    
                    if images_after > images_before:
                        print("❌ FAILED: New images were created in gallery (API-only mode not working)")
                    else:
                        print("✅ SUCCESS: No new images created in gallery (API-only mode working)")
                        
                else:
                    error_data = await response.json()
                    print(f"❌ API error {response.status}: {error_data}")
                    
        except Exception as e:
            print(f"❌ Request failed: {e}")

async def main():
    """Run the test."""
    print("🚀 Testing API-only mode behavior")
    print("=" * 50)
    
    await test_api_only_mode()
    
    print("\n🎉 Test completed!")

if __name__ == "__main__":
    asyncio.run(main())
