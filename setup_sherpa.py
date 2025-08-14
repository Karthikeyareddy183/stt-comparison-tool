#!/usr/bin/env python3
"""
Setup script for downloading Sherpa-ONNX models
"""

import os
import urllib.request
import zipfile
import sys


def download_file(url, filename):
    """Download a file with progress indication"""
    print(f"Downloading {filename}...")
    try:
        urllib.request.urlretrieve(url, filename)
        print(f"✓ Downloaded {filename}")
        return True
    except Exception as e:
        print(f"✗ Failed to download {filename}: {e}")
        return False


def extract_zip(zip_path, extract_to):
    """Extract a zip file"""
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"✓ Extracted {zip_path}")
        os.remove(zip_path)  # Clean up zip file
        return True
    except Exception as e:
        print(f"✗ Failed to extract {zip_path}: {e}")
        return False


def setup_sherpa_models():
    """Download and setup Sherpa-ONNX models"""

    # Create models directory
    models_dir = "sherpa_models"
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
        print(f"Created {models_dir} directory")

    # Model URLs (using a proper offline English model)
    model_urls = {
        "sherpa-onnx-zipformer-en-2023-04-01.tar.bz2":
        "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-en-2023-04-01.tar.bz2"
    }

    print("Setting up Sherpa-ONNX models...")
    print("Note: This will download a lightweight English model (~40MB)")

    for filename, url in model_urls.items():
        filepath = os.path.join(models_dir, filename)

        if os.path.exists(filepath.replace('.tar.bz2', '')):
            print(f"✓ Model already exists: {filename}")
            continue

        if download_file(url, filepath):
            # Extract tar.bz2 file
            import tarfile
            try:
                with tarfile.open(filepath, 'r:bz2') as tar:
                    tar.extractall(models_dir)
                print(f"✓ Extracted {filename}")
                os.remove(filepath)  # Clean up archive
            except Exception as e:
                print(f"✗ Failed to extract {filename}: {e}")

    print("\n✓ Sherpa-ONNX setup complete!")
    print("The models are ready to use.")


if __name__ == "__main__":
    print("Sherpa-ONNX Model Setup")
    print("=" * 30)

    try:
        setup_sherpa_models()
    except KeyboardInterrupt:
        print("\n\nSetup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Setup failed: {e}")
        sys.exit(1)
