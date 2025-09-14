#!/usr/bin/env python3
"""
Test Diffusers Compressed Pipeline
=================================

This script tests loading the compressed model through the diffusers-compatible structure
and attempts real image generation.
"""

import torch
import os
import logging
import time
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_compressed_diffusers_pipeline():
    """Test loading and using the compressed model through diffusers."""
    logger.info("🧪 Testing compressed model with diffusers pipeline...")
    
    try:
        from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel, AutoencoderKL
        from transformers import CLIPTextModel, CLIPTextModelWithProjection, CLIPTokenizer
        from diffusers.schedulers import EulerDiscreteScheduler
        
        # Path to our compressed diffusers-compatible model
        compressed_model_path = "/Users/bozoegg/Desktop/async/compressed_diffusers_model"
        
        logger.info(f"Loading compressed model from: {compressed_model_path}")
        
        # Load individual components from our compressed model
        logger.info("Loading UNet from compressed model...")
        unet = UNet2DConditionModel.from_pretrained(
            compressed_model_path,
            subfolder="unet",
            torch_dtype=torch.float16
        )
        logger.info(f"✅ UNet loaded: {sum(p.numel() for p in unet.parameters()):,} parameters")
        
        logger.info("Loading VAE from compressed model...")
        vae = AutoencoderKL.from_pretrained(
            compressed_model_path,
            subfolder="vae",
            torch_dtype=torch.float16
        )
        logger.info(f"✅ VAE loaded: {sum(p.numel() for p in vae.parameters()):,} parameters")
        
        # For text encoders and tokenizers, we'll use the standard ones since
        # the compressed text encoders have naming mismatches
        logger.info("Loading text encoders and tokenizers...")
        text_encoder = CLIPTextModel.from_pretrained(
            "openai/clip-vit-large-patch14",
            torch_dtype=torch.float16
        )
        
        text_encoder_2 = CLIPTextModelWithProjection.from_pretrained(
            "laion/CLIP-ViT-bigG-14-laion2B-39B-b160k",
            torch_dtype=torch.float16
        )
        
        tokenizer = CLIPTokenizer.from_pretrained("openai/clip-vit-large-patch14")
        tokenizer_2 = CLIPTokenizer.from_pretrained("laion/CLIP-ViT-bigG-14-laion2B-39B-b160k")
        
        # Create scheduler
        scheduler = EulerDiscreteScheduler.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            subfolder="scheduler"
        )
        
        logger.info("✅ All components loaded")
        
        # Create the pipeline
        logger.info("Creating SDXL pipeline with compressed components...")
        pipeline = StableDiffusionXLPipeline(
            vae=vae,
            text_encoder=text_encoder,
            text_encoder_2=text_encoder_2,
            tokenizer=tokenizer,
            tokenizer_2=tokenizer_2,
            unet=unet,
            scheduler=scheduler,
            requires_safety_checker=False
        )
        
        logger.info("✅ Pipeline created with compressed UNet and VAE!")
        
        return pipeline
        
    except Exception as e:
        logger.error(f"❌ Failed to create compressed pipeline: {e}")
        return None

def generate_test_images(pipeline):
    """Generate test images using the compressed model pipeline."""
    if pipeline is None:
        logger.error("No pipeline available")
        return False
    
    logger.info("🎨 Generating test images with compressed model...")
    
    try:
        # Move to GPU if available
        device = "cuda" if torch.cuda.is_available() else "cpu"
        pipeline = pipeline.to(device)
        logger.info(f"Using device: {device}")
        
        # Test prompts
        test_prompts = [
            "a beautiful landscape with mountains and a lake, high quality, detailed",
            "a cute cat sitting on a windowsill, photorealistic"
        ]
        
        results = []
        
        for i, prompt in enumerate(test_prompts):
            logger.info(f"Generating image {i+1}/{len(test_prompts)}: '{prompt}'")
            
            start_time = time.time()
            
            try:
                with torch.autocast(device):
                    image = pipeline(
                        prompt=prompt,
                        negative_prompt="blurry, low quality, distorted",
                        num_inference_steps=20,
                        guidance_scale=7.5,
                        width=1024,
                        height=1024,
                        generator=torch.Generator(device=device).manual_seed(42 + i)
                    ).images[0]
                
                generation_time = time.time() - start_time
                logger.info(f"✅ Generated in {generation_time:.2f} seconds")
                
                # Save the image
                output_path = f"/Users/bozoegg/Desktop/async/compressed_diffusers_image_{i+1}.png"
                image.save(output_path)
                logger.info(f"✅ Image saved to: {output_path}")
                
                results.append({
                    'prompt': prompt,
                    'time': generation_time,
                    'path': output_path,
                    'success': True
                })
                
            except Exception as e:
                logger.error(f"❌ Generation failed for prompt {i+1}: {e}")
                results.append({
                    'prompt': prompt,
                    'time': 0,
                    'path': None,
                    'success': False
                })
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Image generation failed: {e}")
        return None

def main():
    """Main test function."""
    logger.info("🔍 Testing Compressed Model with Diffusers Pipeline")
    
    try:
        # Test 1: Create compressed pipeline
        logger.info("\n=== Test 1: Creating Compressed Diffusers Pipeline ===")
        pipeline = test_compressed_diffusers_pipeline()
        
        if pipeline is None:
            logger.error("❌ Failed to create compressed pipeline")
            return
        
        # Test 2: Generate images
        logger.info("\n=== Test 2: Generating Images with Compressed Model ===")
        results = generate_test_images(pipeline)
        
        if results is None:
            logger.error("❌ Image generation failed")
            return
        
        # Summary
        logger.info("\n=== Test Summary ===")
        logger.info(f"Pipeline creation: ✅ SUCCESS")
        
        successful_generations = sum(1 for r in results if r['success'])
        total_generations = len(results)
        
        logger.info(f"Image generation: {successful_generations}/{total_generations} successful")
        
        if successful_generations > 0:
            total_time = sum(r['time'] for r in results if r['success'])
            avg_time = total_time / successful_generations
            logger.info(f"Average generation time: {avg_time:.2f} seconds")
            
            for i, result in enumerate(results):
                if result['success']:
                    logger.info(f"  ✅ Image {i+1}: {result['time']:.2f}s - {result['path']}")
                else:
                    logger.info(f"  ❌ Image {i+1}: Failed")
        
        if successful_generations > 0:
            logger.info("🎉 SUCCESS! Compressed model generated real images through diffusers!")
            logger.info("🚀 Your compressed SDXL model is working with diffusers!")
        else:
            logger.warning("⚠️ No successful image generations")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")

if __name__ == "__main__":
    main()
