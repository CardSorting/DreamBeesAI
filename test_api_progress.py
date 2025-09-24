#!/usr/bin/env python3
"""
Test API Progress with Huey Integration
=====================================

This script tests the API with clear progress reporting and proper Huey task handling.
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

def test_simple_generation_with_progress():
    """Test image generation with clear progress reporting."""
    logger.info("🧪 Testing image generation with progress...")
    
    try:
        # Prepare a simple generation request
        request_data = {
            "prompt": "A simple test image",
            "negative_prompt": "blurry",
            "size": "512x512",
            "num_inference_steps": 3,  # Very few steps for quick testing
            "guidance_scale": 7.0,
            "model": "GALFreak",
            "seed": 42
        }
        
        logger.info(f"📤 Sending generation request...")
        logger.info(f"   Prompt: {request_data['prompt']}")
        logger.info(f"   Model: {request_data['model']}")
        logger.info(f"   Steps: {request_data['num_inference_steps']}")
        
        # Send request with timeout
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/v1/images/generations",
            json=request_data,
            timeout=60  # 1 minute timeout
        )
        
        elapsed_time = time.time() - start_time
        logger.info(f"⏱️ Request completed in {elapsed_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            logger.info("✅ Generation successful!")
            logger.info(f"📊 Response structure: {list(data.keys())}")
            
            if "data" in data and len(data["data"]) > 0:
                image_data = data["data"][0]
                logger.info(f"📊 Image data: {list(image_data.keys())}")
                if "b64_json" in image_data:
                    logger.info(f"📊 Image size: {len(image_data['b64_json'])} characters")
                return True
            else:
                logger.error("❌ No image data in response")
                return False
        else:
            logger.error(f"❌ Generation failed: {response.status_code}")
            logger.error(f"❌ Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        logger.error("❌ Request timed out - this suggests Huey tasks are not being processed")
        return False
    except Exception as e:
        logger.error(f"❌ Generation test failed: {e}")
        return False

def test_streaming_generation_with_progress():
    """Test streaming generation with clear progress reporting."""
    logger.info("🧪 Testing streaming generation with progress...")
    
    try:
        # Prepare a simple generation request
        request_data = {
            "prompt": "A simple test image",
            "negative_prompt": "blurry",
            "size": "512x512",
            "num_inference_steps": 3,  # Very few steps for quick testing
            "guidance_scale": 7.0,
            "model": "GALFreak",
            "seed": 123
        }
        
        logger.info(f"📤 Sending streaming generation request...")
        logger.info(f"   Prompt: {request_data['prompt']}")
        logger.info(f"   Model: {request_data['model']}")
        logger.info(f"   Steps: {request_data['num_inference_steps']}")
        
        # Send streaming request
        start_time = time.time()
        response = requests.post(
            f"{API_BASE_URL}/v1/images/generations/stream",
            json=request_data,
            stream=True,
            timeout=60  # 1 minute timeout
        )
        
        if response.status_code == 200:
            logger.info("✅ Streaming response received!")
            
            # Process streaming response with clear progress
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
                                
                                status = data.get('status', 'unknown')
                                message = data.get('message', '')
                                
                                logger.info(f"📊 Progress: {status} - {message}")
                                
                                if status == 'completed':
                                    final_result = data
                                    elapsed_time = time.time() - start_time
                                    logger.info(f"🎉 Generation completed in {elapsed_time:.2f} seconds!")
                                    break
                                elif status == 'error':
                                    logger.error(f"❌ Generation error: {message}")
                                    return False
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
            
    except requests.exceptions.Timeout:
        logger.error("❌ Streaming request timed out - this suggests Huey tasks are not being processed")
        return False
    except Exception as e:
        logger.error(f"❌ Streaming generation test failed: {e}")
        return False

def test_huey_task_submission():
    """Test Huey task submission directly."""
    logger.info("🧪 Testing Huey task submission...")
    
    try:
        # Import Huey components
        sys.path.insert(0, str(Path(__file__).parent))
        from huey_config import get_huey, get_queue_stats
        from huey_tasks import submit_generation_task
        
        # Clear any existing tasks
        huey = get_huey()
        huey.clear()
        
        # Submit a test task
        generation_params = {
            "prompt": "A simple test image",
            "negative_prompt": "blurry",
            "width": 512,
            "height": 512,
            "num_inference_steps": 3,
            "guidance_scale": 7.0,
            "model_name": "GALFreak",
            "seed": 42
        }
        
        logger.info("📤 Submitting task to Huey...")
        task_id = submit_generation_task(generation_params, "test-session")
        logger.info(f"✅ Task submitted: {task_id}")
        
        # Check queue stats
        stats = get_queue_stats()
        logger.info(f"📊 Queue stats: {stats}")
        
        # Wait and check again
        logger.info("⏳ Waiting 10 seconds for task processing...")
        time.sleep(10)
        
        stats_after = get_queue_stats()
        logger.info(f"📊 Queue stats after: {stats_after}")
        
        # Check if task was processed
        if stats_after['pending'] < stats['pending']:
            logger.info("✅ Task was processed by consumer!")
            return True
        else:
            logger.warning("⚠️ Task was not processed - consumer may not be working")
            return False
            
    except Exception as e:
        logger.error(f"❌ Huey task submission test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function."""
    logger.info("🚀 Starting API progress tests...")
    
    tests_passed = 0
    total_tests = 3
    
    # Test 1: Huey Task Submission
    if test_huey_task_submission():
        tests_passed += 1
        logger.info("✅ Test 1 passed: Huey Task Submission")
    else:
        logger.error("❌ Test 1 failed: Huey Task Submission")
    
    # Test 2: Simple Generation
    if test_simple_generation_with_progress():
        tests_passed += 1
        logger.info("✅ Test 2 passed: Simple Generation")
    else:
        logger.error("❌ Test 2 failed: Simple Generation")
    
    # Test 3: Streaming Generation
    if test_streaming_generation_with_progress():
        tests_passed += 1
        logger.info("✅ Test 3 passed: Streaming Generation")
    else:
        logger.error("❌ Test 3 failed: Streaming Generation")
    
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
