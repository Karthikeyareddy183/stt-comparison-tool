#!/usr/bin/env python3
"""
Batch transcription using Sherpa-ONNX GigaSpeech model
"""

import os
import csv
import sherpa_onnx
import numpy as np
import soundfile as sf
from scipy import signal
from pydub import AudioSegment

# -------------------------------
# 1. Paths
# -------------------------------
MODEL_DIR = "sherpa_models/sherpa-onnx-zipformer-gigaspeech-2023-12-12"
AUDIO_DIR = "output500/audio"      # folder with your input audios
OUTPUT_CSV = "transcriptionsSherpa.csv"

# -------------------------------
# 2. Init Sherpa recognizer
# -------------------------------
def init_sherpa():
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=f"{MODEL_DIR}/encoder-epoch-30-avg-1.onnx",
        decoder=f"{MODEL_DIR}/decoder-epoch-30-avg-1.onnx",
        joiner=f"{MODEL_DIR}/joiner-epoch-30-avg-1.onnx",
        tokens=f"{MODEL_DIR}/tokens.txt",
    )

recognizer = init_sherpa()
print("✓ Loaded Sherpa-ONNX GigaSpeech model")

# -------------------------------
# 3. Helper: ensure audio is 16kHz mono wav
# -------------------------------
def to_wav16k_mono(audio_path):
    wav_path = os.path.splitext(audio_path)[0] + "_16k.wav"
    audio = AudioSegment.from_file(audio_path)
    audio = audio.set_frame_rate(16000).set_channels(1)
    audio.export(wav_path, format="wav")
    return wav_path

# -------------------------------
# 4. Transcribe one file
# -------------------------------
def transcribe(audio_path):
    if not audio_path.lower().endswith(".wav"):
        audio_path = to_wav16k_mono(audio_path)

    data, sr = sf.read(audio_path)
    if len(data.shape) > 1:
        data = data[:, 0]
    if sr != 16000:
        data = signal.resample(data, int(len(data) * 16000 / sr))

    stream = recognizer.create_stream()
    stream.accept_waveform(16000, data.astype(np.float32))
    recognizer.decode_stream(stream)
    return stream.result.text.strip()

# -------------------------------
# 5. Batch transcribe folder
# -------------------------------
def batch_transcribe():
    results = []
    files = [f for f in os.listdir(AUDIO_DIR)
             if f.lower().endswith((".wav", ".mp3", ".flac", ".webm"))]

    if not files:
        print("⚠️ No audio files found in", AUDIO_DIR)
        return

    for i, fname in enumerate(sorted(files), 1):
        path = os.path.join(AUDIO_DIR, fname)
        print(f"[{i}/{len(files)}] Transcribing {fname}...")
        try:
            text = transcribe(path)
        except Exception as e:
            text = f"ERROR: {e}"
        results.append((fname, text))

    # Save to CSV
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "transcription"])
        writer.writerows(results)

    print(f"\n✓ Done! Transcriptions saved to {OUTPUT_CSV}")

# -------------------------------
if __name__ == "__main__":
    batch_transcribe()
