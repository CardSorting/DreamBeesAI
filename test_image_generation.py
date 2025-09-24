#!/usr/bin/env python3
"""
Test Image Generation with Native Queue
======================================

Test script to verify image generation works correctly with the native task queue.
"""

import asyncio
import logging
import time
import requests
import json
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# API base URL
API_BASE = "http://localhost:8000"

def test_image_generation():
    """Test image generation via API."""
    logger.info("🧪 Testing image generation with native queue...")
    
    # Test data - using an actual available model
    test_request = {
        "model": "GALFreak",  # Use actual SDXL model name
        "prompt": "A beautiful sunset over a mountain landscape, digital art, high quality",
        "n": 1,
        "size": "512x512",
        "response_format": "url",
        "quality": "standard",
        "negative_prompt": "blurry, low quality, distorted",
        "num_inference_steps": 20,
        "guidance_scale": 7.0,
        "seed": 42,
        "scheduler": "DPM++ 2M"
    }
    
    try:
        # Make the request
        logger.info(f"📤 Sending image generation request...")
        logger.info(f"📝 Prompt: {test_request['prompt']}")
        
        response = requests.post(
            f"{API_BASE}/v1/images/generations",
            json=test_request,
            headers={"Content-Type": "application/json"},
            timeout=300  # 5 minutes timeout
        )
        
        if response.status_code == 200:
            result = response.json()
            logger.info("✅ Image generation successful!")
            logger.info(f"📊 Response: {json.dumps(result, indent=2)}")
            
            # Check if image URL is provided
            if result.get('data') and len(result['data']) > 0:
                image_data = result['data'][0]
                if image_data.get('url'):
                    logger.info(f"🖼️ Image URL: {image_data['url']}")
                    return True
                else:
                    logger.error("❌ No image URL in response")
                    return False
            else:
                logger.error("❌ No image data in response")
                return False
        else:
            logger.error(f"❌ Request failed with status {response.status_code}")
            logger.error(f"❌ Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        logger.error("❌ Request timed out")
        return False
    except requests.exceptions.ConnectionError:
        logger.error("❌ Could not connect to API server")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        return False

def test_queue_stats():
    """Test queue statistics endpoint."""
    logger.info("🧪 Testing queue statistics...")
    
    try:
        response = requests.get(f"{API_BASE}/tasks/queue/stats")
        
        if response.status_code == 200:
            stats = response.json()
            logger.info("✅ Queue stats retrieved successfully!")
            logger.info(f"📊 Stats: {json.dumps(stats, indent=2)}")
            return True
        else:
            logger.error(f"❌ Failed to get queue stats: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error getting queue stats: {e}")
        return False

def test_health_check():
    """Test health check endpoint."""
    logger.info("🧪 Testing health check...")
    
    try:
        response = requests.get(f"{API_BASE}/health")
        
        if response.status_code == 200:
            health = response.json()
            logger.info("✅ Health check passed!")
            logger.info(f"📊 Health: {json.dumps(health, indent=2)}")
            return True
        else:
            logger.error(f"❌ Health check failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error in health check: {e}")
        return False

def test_models_list():
    """Test models list endpoint."""
    logger.info("🧪 Testing models list...")
    
    try:
        response = requests.get(f"{API_BASE}/models")
        
        if response.status_code == 200:
            models = response.json()
            logger.info("✅ Models list retrieved successfully!")
            logger.info(f"📊 Available models: {len(models.get('models', {}))}")
            
            # List available models
            for model_name, model_info in models.get('models', {}).items():
                logger.info(f"  - {model_name}: {model_info.get('architecture', 'unknown')}")
            
            return True
        else:
            logger.error(f"❌ Failed to get models: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error getting models: {e}")
        return False

def wait_for_server(max_wait=30):
    """Wait for the server to be ready."""
    logger.info("⏳ Waiting for server to be ready...")
    
    start_time = time.time()
    while time.time() - start_time < max_wait:
        try:
            response = requests.get(f"{API_BASE}/health", timeout=5)
            if response.status_code == 200:
                logger.info("✅ Server is ready!")
                return True
        except:
            pass
        
        time.sleep(1)
        logger.info("⏳ Still waiting for server...")
    
    logger.error("❌ Server did not become ready in time")
    return False

def main():
    """Run all tests."""
    logger.info("🚀 Starting image generation tests with native queue...")
    
    # Wait for server to be ready
    if not wait_for_server():
        logger.error("💥 Server not ready, exiting")
        return 1
    
    tests = [
        ("Health Check", test_health_check),
        ("Models List", test_models_list),
        ("Queue Stats", test_queue_stats),
        ("Image Generation", test_image_generation),
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\n{'='*50}")
        logger.info(f"Running test: {test_name}")
        logger.info(f"{'='*50}")
        
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                logger.info(f"✅ {test_name} PASSED")
            else:
                logger.error(f"❌ {test_name} FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} FAILED with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info(f"\n{'='*50}")
    logger.info("TEST SUMMARY")
    logger.info(f"{'='*50}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 All tests passed! Native queue image generation is working correctly.")
        return 0
    else:
        logger.error("💥 Some tests failed. Check the logs above.")
        return 1

if __name__ == "__main__":
    exit(main())
