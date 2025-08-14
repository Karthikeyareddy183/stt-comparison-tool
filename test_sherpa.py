#!/usr/bin/env python3
"""
Test script for Sherpa-ONNX model loading
"""

import os
import sys

try:
    import sherpa_onnx
    print("✓ sherpa_onnx imported successfully")
except ImportError as e:
    print(f"✗ Failed to import sherpa_onnx: {e}")
    sys.exit(1)


def test_sherpa_model():
    model_dir = "sherpa_models/sherpa-onnx-streaming-zipformer-en-2023-06-26"

    print(f"Checking model directory: {model_dir}")
    if not os.path.exists(model_dir):
        print(f"✗ Model directory not found: {model_dir}")
        return False

    # List files in model directory
    files = os.listdir(model_dir)
    print(f"Files in model directory: {files}")

    # Check for required files
    required_files = [
        "encoder-epoch-99-avg-1-chunk-16-left-128.onnx",
        "decoder-epoch-99-avg-1-chunk-16-left-128.onnx",
        "joiner-epoch-99-avg-1-chunk-16-left-128.onnx",
        "tokens.txt"
    ]

    for file in required_files:
        file_path = os.path.join(model_dir, file)
        if os.path.exists(file_path):
            print(f"✓ Found: {file}")
        else:
            print(f"✗ Missing: {file}")
            return False

    # Try to load the model using OfflineRecognizer
    try:
        print("Attempting to load Sherpa-ONNX model with OfflineRecognizer...")

        # Try using the from_transducer method
        recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=f"{model_dir}/encoder-epoch-99-avg-1-chunk-16-left-128.onnx",
            decoder=f"{model_dir}/decoder-epoch-99-avg-1-chunk-16-left-128.onnx",
            joiner=f"{model_dir}/joiner-epoch-99-avg-1-chunk-16-left-128.onnx",
            tokens=f"{model_dir}/tokens.txt",
        )
        print("✓ Sherpa-ONNX model loaded successfully with OfflineRecognizer!")
        return True

    except Exception as e:
        print(f"✗ Failed with OfflineRecognizer: {e}")

        # Try alternative approach
        try:
            print("Trying alternative configuration...")
            config = sherpa_onnx.OfflineRecognizerConfig(
                model_config=sherpa_onnx.OfflineModelConfig(
                    transducer=sherpa_onnx.OfflineTransducerModelConfig(
                        encoder_filename=f"{model_dir}/encoder-epoch-99-avg-1-chunk-16-left-128.onnx",
                        decoder_filename=f"{model_dir}/decoder-epoch-99-avg-1-chunk-16-left-128.onnx",
                        joiner_filename=f"{model_dir}/joiner-epoch-99-avg-1-chunk-16-left-128.onnx",
                    ),
                    tokens=f"{model_dir}/tokens.txt",
                )
            )
            recognizer = sherpa_onnx.OfflineRecognizer(config)
            print("✓ Sherpa-ONNX model loaded successfully with config!")
            return True
        except Exception as e2:
            print(f"✗ Failed with config approach: {e2}")
            return False


if __name__ == "__main__":
    print("Sherpa-ONNX Model Test")
    print("=" * 30)

    success = test_sherpa_model()
    if success:
        print("\n🎉 Sherpa-ONNX is ready to use!")
    else:
        print("\n❌ Sherpa-ONNX setup needs attention")
        sys.exit(1)
