#!/usr/bin/env python3
"""
Quick start script for STT Comparison Tool
"""

import subprocess
import sys
import os


def install_basic_requirements():
    """Install basic requirements for Groq and Deepgram"""
    print("Installing basic requirements (Groq + Deepgram)...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Basic requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install basic requirements: {e}")
        return False


def install_optional_requirements():
    """Install optional requirements for all models"""
    print("\nInstalling optional requirements (Mistral + Sherpa-ONNX)...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", "requirements-full.txt"])
        print("✓ All requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install optional requirements: {e}")
        print("You can still use Groq and Deepgram without these.")
        return False


def check_env_file():
    """Check if .env file exists and has API keys"""
    if not os.path.exists('.env'):
        print("⚠️  .env file not found!")
        return False

    with open('.env', 'r') as f:
        content = f.read()

    has_groq = 'GROQ_API_KEY=' in content and 'your_' not in content
    has_deepgram = 'DEEPGRAM_API_KEY=' in content and 'your_' not in content

    if has_groq and has_deepgram:
        print("✓ API keys configured!")
        return True
    else:
        print("⚠️  Please configure your API keys in .env file")
        return False


def start_app():
    """Start the Flask application"""
    print("\n🚀 Starting STT Comparison Tool...")
    print("Open your browser to: http://localhost:5000")
    print("Press Ctrl+C to stop the server")

    try:
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Thanks for using STT Comparison Tool!")


def main():
    print("🎤 STT Comparison Tool - Quick Start")
    print("=" * 40)

    # Install basic requirements
    if not install_basic_requirements():
        print("Failed to install basic requirements. Please check your Python environment.")
        return

    # Check API keys
    env_ok = check_env_file()

    # Ask about optional requirements
    print("\nDo you want to install optional models? (y/n)")
    print("- Mistral AI (placeholder)")
    print("- Sherpa-ONNX (local offline STT)")

    choice = input("Install optional models? [y/N]: ").lower().strip()

    if choice in ['y', 'yes']:
        install_optional_requirements()

    if not env_ok:
        print("\n📝 Please edit .env file with your API keys before starting:")
        print("- GROQ_API_KEY=your_actual_groq_key")
        print("- DEEPGRAM_API_KEY=your_actual_deepgram_key")
        print("\nThen run: python app.py")
        return

    # Start the application
    start_app()


if __name__ == "__main__":
    main()
