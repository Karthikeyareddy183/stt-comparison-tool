#!/usr/bin/env python3
"""
Test script for offline Sherpa-ONNX model
"""

import os
import sys

try:
    import sherpa_onnx
    print("✓ sherpa_onnx imported successfully")
except ImportError as e:
    print(f"✗ Failed to import sherpa_onnx: {e}")
    sys.exit(1)


def test_offline_model():
    model_dir = "sherpa_models/sherpa-onnx-zipformer-en-2023-04-01"

    print(f"Checking offline model directory: {model_dir}")
    if not os.path.exists(model_dir):
        print(f"✗ Model directory not found: {model_dir}")
        return False

    # Check for required files
    required_files = [
        "encoder-epoch-99-avg-1.onnx",
        "decoder-epoch-99-avg-1.onnx",
        "joiner-epoch-99-avg-1.onnx",
        "tokens.txt"
    ]

    for file in required_files:
        file_path = os.path.join(model_dir, file)
        if os.path.exists(file_path):
            print(f"✓ Found: {file}")
        else:
            print(f"✗ Missing: {file}")
            return False

    # Try to load the offline model
    try:
        print("Attempting to load offline Sherpa-ONNX model...")

        recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=f"{model_dir}/encoder-epoch-99-avg-1.onnx",
            decoder=f"{model_dir}/decoder-epoch-99-avg-1.onnx",
            joiner=f"{model_dir}/joiner-epoch-99-avg-1.onnx",
            tokens=f"{model_dir}/tokens.txt",
        )
        print("✓ Offline Sherpa-ONNX model loaded successfully!")

        # Test with a simple audio stream
        stream = recognizer.create_stream()
        print("✓ Stream created successfully!")

        return True

    except Exception as e:
        print(f"✗ Failed to load offline model: {e}")
        return False


if __name__ == "__main__":
    print("Offline Sherpa-ONNX Model Test")
    print("=" * 35)

    success = test_offline_model()
    if success:
        print("\n🎉 Offline Sherpa-ONNX is ready to use!")
    else:
        print("\n❌ Offline Sherpa-ONNX setup needs attention")
        sys.exit(1)
