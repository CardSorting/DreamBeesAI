#!/usr/bin/env python3
"""
Test script for image saving functionality
==========================================

This script tests the new image saving endpoint by:
1. Creating a simple test image
2. Converting it to base64
3. Sending it to the /save-image endpoint
4. Verifying the image was saved correctly
"""

import base64
import io
import requests
from PIL import Image
import json

def create_test_image():
    """Create a simple test image."""
    # Create a simple 256x256 colored image
    img = Image.new('RGB', (256, 256), color='lightblue')
    
    # Add some text or pattern to make it identifiable
    # For now, just create a simple gradient-like pattern
    pixels = img.load()
    for x in range(256):
        for y in range(256):
            # Create a simple gradient
            r = x
            g = y
            b = (x + y) // 2
            pixels[x, y] = (r % 256, g % 256, b % 256)
    
    return img

def image_to_base64(image):
    """Convert PIL Image to base64 string."""
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return img_str

def test_save_image():
    """Test the save image endpoint."""
    # Create test image
    test_image = create_test_image()
    base64_data = image_to_base64(test_image)
    
    # Prepare request
    url = "http://localhost:8000/api/save-image"
    payload = {
        "image_data": base64_data,
        "filename": "test-image-saved.png"
    }
    
    try:
        print("🧪 Testing image saving endpoint...")
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ Image saved successfully!")
                print(f"📁 URL: {result.get('url')}")
                print(f"💬 Message: {result.get('message')}")
                
                # Verify the image exists by trying to access it
                image_url = f"http://localhost:8000{result.get('url')}"
                img_response = requests.get(image_url, timeout=10)
                if img_response.status_code == 200:
                    print("✅ Image is accessible via public URL!")
                else:
                    print(f"❌ Image not accessible: HTTP {img_response.status_code}")
            else:
                print(f"❌ Save failed: {result.get('error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Make sure the FastAPI server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_save_image()
