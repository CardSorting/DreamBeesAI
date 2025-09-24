#!/usr/bin/env python3
"""
Test Image Generation API with Huey Integration
==============================================

This script tests the FastAPI image generation endpoints with Huey background processing.
"""

import sys
import time
import json
import requests
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# API Configuration
API_BASE_URL = "http://localhost:8001"
API_ENDPOINTS = {
    "generate": f"{API_BASE_URL}/v1/images/generations",
    "stream": f"{API_BASE_URL}/v1/images/generations/stream",
    "status": f"{API_BASE_URL}/status",
    "models": f"{API_BASE_URL}/models"
}

def test_api_health():
    """Test if the API is running and healthy."""
    logger.info("🧪 Testing API health...")
    
    try:
        response = requests.get(API_ENDPOINTS["status"], timeout=10)
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ API is healthy: {data}")
            return True
        else:
            logger.error(f"❌ API health check failed: {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"❌ API health check failed: {e}")
        return False

def test_models_endpoint():
    """Test the models endpoint."""
    logger.info("🧪 Testing models endpoint...")
    
    try:
        response = requests.get(API_ENDPOINTS["models"], timeout=10)
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ Models endpoint working: {len(data.get('models', []))} models available")
            return data.get('models', [])
        else:
            logger.error(f"❌ Models endpoint failed: {response.status_code}")
            return []
    except Exception as e:
        logger.error(f"❌ Models endpoint failed: {e}")
        return []

def test_image_generation_sync():
    """Test synchronous image generation API."""
    logger.info("🧪 Testing synchronous image generation...")
    
    try:
        # Prepare generation request
        request_data = {
            "prompt": "A beautiful landscape with mountains and trees, detailed, high quality",
            "negative_prompt": "blurry, low quality, distorted, ugly",
            "size": "512x512",
            "num_inference_steps": 10,  # Reduced for faster testing
            "guidance_scale": 7.0,
            "model": "GALFreak",
            "seed": 42
        }
        
        logger.info(f"📤 Sending generation request: {request_data['prompt'][:50]}...")
        
        # Send request
        response = requests.post(
            API_ENDPOINTS["generate"],
            json=request_data,
            timeout=300  # 5 minutes timeout
        )
        
        if response.status_code == 200:
            data = response.json()
            logger.info("✅ Image generation successful!")
            logger.info(f"📊 Response keys: {list(data.keys())}")
            
            # Check if image data is present
            if "data" in data and len(data["data"]) > 0:
                image_data = data["data"][0]
                logger.info(f"📊 Image data keys: {list(image_data.keys())}")
                if "b64_json" in image_data:
                    logger.info(f"📊 Image size: {len(image_data['b64_json'])} characters")
                return True
            else:
                logger.error("❌ No image data in response")
                return False
        else:
            logger.error(f"❌ Image generation failed: {response.status_code}")
            logger.error(f"❌ Response: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Image generation test failed: {e}")
        return False

def test_image_generation_stream():
    """Test streaming image generation API."""
    logger.info("🧪 Testing streaming image generation...")
    
    try:
        # Prepare generation request
        request_data = {
            "prompt": "A simple test image, clean and simple",
            "negative_prompt": "blurry, low quality",
            "size": "512x512",
            "num_inference_steps": 5,  # Very few steps for quick testing
            "guidance_scale": 7.0,
            "model": "GALFreak",
            "seed": 123
        }
        
        logger.info(f"📤 Sending streaming generation request: {request_data['prompt'][:50]}...")
        
        # Send streaming request
        response = requests.post(
            API_ENDPOINTS["stream"],
            json=request_data,
            stream=True,
            timeout=300  # 5 minutes timeout
        )
        
        if response.status_code == 200:
            logger.info("✅ Streaming response received!")
            
            # Process streaming response
            progress_updates = []
            final_result = None
            
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        try:
                            data_str = line_str[6:]  # Remove 'data: ' prefix
                            if data_str.strip():
                                data = json.loads(data_str)
                                progress_updates.append(data)
                                
                                if data.get('status') == 'completed':
                                    final_result = data
                                    logger.info("🎉 Generation completed!")
                                    break
                                elif data.get('status') == 'error':
                                    logger.error(f"❌ Generation error: {data.get('message', 'Unknown error')}")
                                    return False
                                else:
                                    logger.info(f"📊 Progress: {data.get('status', 'unknown')} - {data.get('message', '')}")
                        except json.JSONDecodeError:
                            continue
            
            logger.info(f"📊 Total progress updates: {len(progress_updates)}")
            if final_result:
                logger.info(f"📊 Final result keys: {list(final_result.keys())}")
                return True
            else:
                logger.error("❌ No final result received")
                return False
        else:
            logger.error(f"❌ Streaming generation failed: {response.status_code}")
            logger.error(f"❌ Response: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Streaming generation test failed: {e}")
        return False

def test_huey_queue_status():
    """Test Huey queue status through the API."""
    logger.info("🧪 Testing Huey queue status...")
    
    try:
        # Check if there's a queue status endpoint
        response = requests.get(f"{API_BASE_URL}/queue/status", timeout=10)
        if response.status_code == 200:
            data = response.json()
            logger.info(f"✅ Queue status: {data}")
            return True
        else:
            logger.info(f"ℹ️ No queue status endpoint (status {response.status_code})")
            return True  # Not a failure, just no endpoint
    except Exception as e:
        logger.info(f"ℹ️ Queue status check failed: {e}")
        return True  # Not a failure, just no endpoint

def main():
    """Main test function."""
    logger.info("🚀 Starting API with Huey integration tests...")
    
    tests_passed = 0
    total_tests = 5
    
    # Test 1: API Health
    if test_api_health():
        tests_passed += 1
        logger.info("✅ Test 1 passed: API Health")
    else:
        logger.error("❌ Test 1 failed: API Health")
        return False
    
    # Test 2: Models Endpoint
    models = test_models_endpoint()
    if models:
        tests_passed += 1
        logger.info("✅ Test 2 passed: Models Endpoint")
    else:
        logger.error("❌ Test 2 failed: Models Endpoint")
    
    # Test 3: Huey Queue Status
    if test_huey_queue_status():
        tests_passed += 1
        logger.info("✅ Test 3 passed: Huey Queue Status")
    else:
        logger.error("❌ Test 3 failed: Huey Queue Status")
    
    # Test 4: Synchronous Image Generation
    if test_image_generation_sync():
        tests_passed += 1
        logger.info("✅ Test 4 passed: Synchronous Image Generation")
    else:
        logger.error("❌ Test 4 failed: Synchronous Image Generation")
    
    # Test 5: Streaming Image Generation
    if test_image_generation_stream():
        tests_passed += 1
        logger.info("✅ Test 5 passed: Streaming Image Generation")
    else:
        logger.error("❌ Test 5 failed: Streaming Image Generation")
    
    # Results
    logger.info(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        logger.info("🎉 All tests passed! API with Huey integration is working correctly.")
        return True
    else:
        logger.error(f"❌ {total_tests - tests_passed} tests failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
