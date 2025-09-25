#!/usr/bin/env python3
"""
Create model registry for DreamBeesArt RunPod worker
"""
import json
import os
from pathlib import Path

def create_model_registry():
    """Create a registry of available models"""
    models = {
        'noobaixl': [],
        'sd15': [],
        'vpred': [],
        'lora': []
    }

    # Determine base path (Docker container vs local)
    if os.path.exists('/app/model'):
        base_path = Path('/app')
        model_base = Path('/app/model')
    else:
        base_path = Path('.')
        model_base = Path('./model')

    # Scan for NOOBAIXL models
    noobaixl_path = model_base / 'NOOBAIXL'
    if noobaixl_path.exists():
        for model_file in noobaixl_path.glob('*.safetensors'):
            models['noobaixl'].append({
                'name': model_file.stem,
                'path': str(model_file),
                'size': model_file.stat().st_size
            })

    # Scan for SD1.5 models
    sd15_path = model_base / 'sd15'
    if sd15_path.exists():
        for model_file in sd15_path.glob('*.safetensors'):
            models['sd15'].append({
                'name': model_file.stem,
                'path': str(model_file),
                'size': model_file.stat().st_size
            })

    # Scan for V-pred models
    vpred_path = model_base / 'VPRED'
    if vpred_path.exists():
        for model_file in vpred_path.glob('*.safetensors'):
            models['vpred'].append({
                'name': model_file.stem,
                'path': str(model_file),
                'size': model_file.stat().st_size
            })

    # Scan for LoRA models
    lora_path = model_base / 'NOOBAIXL' / 'LoRA'
    if lora_path.exists():
        for model_file in lora_path.glob('*.safetensors'):
            models['lora'].append({
                'name': model_file.stem,
                'path': str(model_file),
                'size': model_file.stat().st_size
            })

    # Save model registry
    registry_path = base_path / 'model_registry.json'
    with open(registry_path, 'w') as f:
        json.dump(models, f, indent=2)

    print('Model registry created successfully')
    print(f'NOOBAIXL models: {len(models["noobaixl"])}')
    print(f'SD1.5 models: {len(models["sd15"])}')
    print(f'V-pred models: {len(models["vpred"])}')
    print(f'LoRA models: {len(models["lora"])}')

    return models

if __name__ == "__main__":
    create_model_registry()
