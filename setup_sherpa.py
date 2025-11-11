# #!/usr/bin/env python3
# """
# Setup script for downloading Sherpa-ONNX models
# """

# import os
# import urllib.request
# import zipfile
# import sys


# def download_file(url, filename):
#     """Download a file with progress indication"""
#     print(f"Downloading {filename}...")
#     try:
#         urllib.request.urlretrieve(url, filename)
#         print(f"✓ Downloaded {filename}")
#         return True
#     except Exception as e:
#         print(f"✗ Failed to download {filename}: {e}")
#         return False


# def extract_zip(zip_path, extract_to):
#     """Extract a zip file"""
#     try:
#         with zipfile.ZipFile(zip_path, 'r') as zip_ref:
#             zip_ref.extractall(extract_to)
#         print(f"✓ Extracted {zip_path}")
#         os.remove(zip_path)  # Clean up zip file
#         return True
#     except Exception as e:
#         print(f"✗ Failed to extract {zip_path}: {e}")
#         return False


# def setup_sherpa_models():
#     """Download and setup Sherpa-ONNX models"""

#     # Create models directory
#     models_dir = "sherpa_models"
#     if not os.path.exists(models_dir):
#         os.makedirs(models_dir)
#         print(f"Created {models_dir} directory")

#     # Model URLs (using a proper offline English model)
#     model_urls = {
#         "sherpa-onnx-zipformer-en-2023-04-01.tar.bz2":
#         "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-en-2023-04-01.tar.bz2"
#     }

#     print("Setting up Sherpa-ONNX models...")
#     print("Note: This will download a lightweight English model (~40MB)")

#     for filename, url in model_urls.items():
#         filepath = os.path.join(models_dir, filename)

#         if os.path.exists(filepath.replace('.tar.bz2', '')):
#             print(f"✓ Model already exists: {filename}")
#             continue

#         if download_file(url, filepath):
#             # Extract tar.bz2 file
#             import tarfile
#             try:
#                 with tarfile.open(filepath, 'r:bz2') as tar:
#                     tar.extractall(models_dir)
#                 print(f"✓ Extracted {filename}")
#                 os.remove(filepath)  # Clean up archive
#             except Exception as e:
#                 print(f"✗ Failed to extract {filename}: {e}")

#     print("\n✓ Sherpa-ONNX setup complete!")
#     print("The models are ready to use.")


# if __name__ == "__main__":
#     print("Sherpa-ONNX Model Setup")
#     print("=" * 30)

#     try:
#         setup_sherpa_models()
#     except KeyboardInterrupt:
#         print("\n\nSetup interrupted by user")
#         sys.exit(1)
#     except Exception as e:
#         print(f"\n✗ Setup failed: {e}")
#         sys.exit(1)

#!/usr/bin/env python3
"""
Setup script for downloading Sherpa-ONNX models
"""

import os
import urllib.request
import sys
import tarfile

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

def extract_tar_bz2(tar_path, extract_to):
    """Extract a .tar.bz2 file"""
    try:
        with tarfile.open(tar_path, 'r:bz2') as tar:
            tar.extractall(extract_to)
        print(f"✓ Extracted {tar_path}")
        os.remove(tar_path)  # Clean up archive
        return True
    except Exception as e:
        print(f"✗ Failed to extract {tar_path}: {e}")
        return False

def setup_sherpa_models():
    """Download and setup Sherpa-ONNX GigaSpeech model"""

    # Create models directory
    models_dir = "sherpa_models"
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
        print(f"Created {models_dir} directory")

    # GigaSpeech model URL
    model_filename = "sherpa-onnx-zipformer-gigaspeech-2023-12-12.tar.bz2"
    model_url = (
        "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/"
        "sherpa-onnx-zipformer-gigaspeech-2023-12-12.tar.bz2"
    )
    model_dir = os.path.join(models_dir, "sherpa-onnx-zipformer-gigaspeech-2023-12-12")

    print("Setting up Sherpa-ONNX GigaSpeech model...")
    print("Note: This is a larger offline model (~300MB).")

    # If already exists, skip download
    if os.path.exists(model_dir):
        print(f"✓ Model already exists: {model_dir}")
        return

    # Download
    filepath = os.path.join(models_dir, model_filename)
    if download_file(model_url, filepath):
        extract_tar_bz2(filepath, models_dir)

    print("\n✓ Sherpa-ONNX GigaSpeech setup complete!")
    print("The model is ready to use.")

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

