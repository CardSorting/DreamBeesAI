#!/usr/bin/env python3
"""
Test script for gallery API functionality
========================================

This script tests the gallery API endpoints by:
1. Testing the /gallery/images endpoint
2. Verifying the response format
"""

import requests
import json

def test_gallery_images():
    """Test the gallery images endpoint."""
    url = "http://localhost:8000/gallery/images"
    
    try:
        print("🧪 Testing gallery images endpoint...")
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                images = result.get("images", [])
                print("✅ Gallery images endpoint working!")
                print(f"📁 Found {len(images)} images in gallery")
                
                if images:
                    print("📸 Sample images:")
                    for i, image in enumerate(images[:5]):  # Show first 5 images
                        print(f"  {i+1}. {image}")
                    if len(images) > 5:
                        print(f"  ... and {len(images) - 5} more")
                else:
                    print("📭 Gallery is empty (no images saved yet)")
                    
            else:
                print(f"❌ API returned error: {result.get('error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Make sure the FastAPI server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_gallery_images()
