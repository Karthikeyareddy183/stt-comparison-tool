#!/usr/bin/env python3
"""
Sherpa ONNX Only - STT Testing Script
Transcribe audio file using Sherpa ONNX model
"""

import os
import time
import random
import difflib

# Sherpa ONNX imports
try:
    import sherpa_onnx
    import numpy as np
    import soundfile as sf
    SHERPA_AVAILABLE = True
except ImportError:
    SHERPA_AVAILABLE = False
    print("❌ Sherpa-ONNX not installed. Install with: pip install sherpa-onnx numpy soundfile scipy")
    exit(1)

# Audio conversion
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    print("⚠️ pydub not available. Install with: pip install pydub")

# Sample texts for reading (around 50 words each)
SAMPLE_TEXTS = [
    """
    Artificial intelligence has revolutionized how we interact with technology daily. Voice assistants help manage schedules while recommendation systems suggest entertainment. Machine learning algorithms analyze data to identify patterns, enabling computers to perform tasks requiring human intelligence. AI applications continue expanding across healthcare, education, transportation, and entertainment industries.
    """.strip(),

    """
    Renewable energy technologies have opened new possibilities for sustainable living. Solar panels and wind turbines generate clean electricity globally. Battery storage systems harness energy when available, storing it for peak demand periods. Electric vehicles reduce fossil fuel dependence and carbon emissions, representing crucial steps toward addressing climate change.
    """.strip(),

    """
    Space exploration captures human imagination and drives scientific discovery. Recent Mars missions provide insights into planetary geology and potential past life. Private companies launch satellites and astronauts, making space more accessible. The International Space Station serves as a microgravity laboratory, advancing our understanding of physics and biology.
    """.strip(),

    """
    Digital communication has transformed global connectivity. Social media platforms enable instant sharing across vast distances. Video conferencing allows families and businesses to collaborate regardless of geographical boundaries. Messaging apps provide real-time conversations bridging time zones and cultures, though raising questions about privacy and digital wellness.
    """.strip(),

    """
    Modern medicine has witnessed remarkable advances improving human life quality and longevity. Precision medicine tailors treatments using genetic information, increasing effectiveness while reducing side effects. Robotic surgery enables minimally invasive procedures with greater precision. Telemedicine makes healthcare accessible in remote areas, offering hope for treating previously incurable conditions.
    """.strip(),
]


def calculate_accuracy(original_text, transcribed_text):
    """Calculate accuracy between original and transcribed text"""
    if not original_text or not transcribed_text:
        return 0.0

    # Normalize texts (lowercase, remove extra spaces)
    original = ' '.join(original_text.lower().split())
    transcribed = ' '.join(transcribed_text.lower().split())

    # Use difflib to calculate similarity
    similarity = difflib.SequenceMatcher(None, original, transcribed).ratio()
    return round(similarity * 100, 2)


def get_random_text():
    """Get a random sample text"""
    return random.choice(SAMPLE_TEXTS)

# Initialize Sherpa-ONNX model


def init_sherpa_onnx():
    if not SHERPA_AVAILABLE:
        print("❌ Sherpa-ONNX not available. Install dependencies first.")
        return None

    try:
        # Try the new offline model first
        model_dir = "sherpa_models/sherpa-onnx-zipformer-en-2023-04-01"

        if os.path.exists(model_dir):
            # Use the proper offline model
            recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
                encoder=f"{model_dir}/encoder-epoch-99-avg-1.onnx",
                decoder=f"{model_dir}/decoder-epoch-99-avg-1.onnx",
                joiner=f"{model_dir}/joiner-epoch-99-avg-1.onnx",
                tokens=f"{model_dir}/tokens.txt",
            )
            print("✓ Sherpa-ONNX offline model loaded successfully")
            return recognizer
        else:
            print(
                "❌ Sherpa-ONNX model not found. Run 'python setup_sherpa.py' to download models.")
            return None

    except Exception as e:
        print(f"❌ Failed to load Sherpa-ONNX model: {e}")
        return None


# Initialize the recognizer
sherpa_recognizer = init_sherpa_onnx()


def transcribe_audio_file(audio_path, original_text=""):
    """Transcribe a given audio file path using Sherpa-ONNX"""
    if not sherpa_recognizer:
        print("❌ Sherpa-ONNX model not loaded")
        return None

    # Convert to WAV if needed
    wav_path = audio_path
    try:
        if PYDUB_AVAILABLE and not audio_path.lower().endswith('.wav'):
            wav_path = audio_path.replace('.webm', '.wav')
            audio = AudioSegment.from_file(audio_path)
            audio = audio.set_frame_rate(16000).set_channels(1)
            audio.export(wav_path, format="wav")
            print(f"✓ Converted audio to WAV format: {wav_path}")
    except Exception as e:
        print(f"⚠️ Audio conversion failed: {e}")
        wav_path = audio_path

    # Sherpa-ONNX Transcription
    try:
        audio_data, sample_rate = sf.read(wav_path)
        if len(audio_data.shape) > 1:
            audio_data = audio_data[:, 0]
        if sample_rate != 16000:
            from scipy import signal
            audio_data = signal.resample(audio_data, int(
                len(audio_data) * 16000 / sample_rate))
        stream = sherpa_recognizer.create_stream()
        stream.accept_waveform(16000, audio_data.astype(np.float32))
        sherpa_recognizer.decode_stream(stream)
        transcript = stream.result.text
        accuracy = calculate_accuracy(original_text, transcript)
        print(f"Transcript: {transcript}")
        print(f"Accuracy: {accuracy}%")
        return transcript
    except Exception as e:
        print(f"Error during transcription: {e}")
        return None


# ---- MAIN USAGE ----
if __name__ == '__main__':
    # Set your audio path and (optionally) original text here:
    # <-- Change this to your audio file path
    audio_path = "audio_test_output/cleaned_audio.wav"
    original_text = ""  # <-- Optionally, set the reference text for accuracy

    transcribe_audio_file(audio_path, original_text)
