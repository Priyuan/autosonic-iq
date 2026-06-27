"""
Script to download required models for offline operation
Reference: Vosk model download from Alphacephei
"""

import os
import sys
import requests
import zipfile
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.config import Config

def download_vosk_model():
    """Download Vosk English model"""
    print("📥 Downloading Vosk model...")
    
    model_url = "https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip"
    model_path = Config.MODELS_DIR / "vosk-model-en-us-0.22.zip"
    extract_path = Config.MODELS_DIR
    
    # Download model
    response = requests.get(model_url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    with open(model_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    # Extract model
    print("📦 Extracting model...")
    with zipfile.ZipFile(model_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
    
    # Clean up zip file
    os.remove(model_path)
    print("✅ Vosk model downloaded successfully!")

def main():
    """Download all required models"""
    Config.ensure_directories()
    
    # Download Vosk model
    download_vosk_model()
    
    print("✅ All models downloaded successfully!")

if __name__ == "__main__":
    main()