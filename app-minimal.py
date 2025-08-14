#!/usr/bin/env python3
"""
Minimal version of STT Comparison Tool for deployment
(without Sherpa-ONNX to reduce size)
"""

import os
import time
import tempfile
import random
import difflib
from flask import Flask, render_template, request, jsonify
from groq import Groq
from deepgram import DeepgramClient, PrerecordedOptions
from openai import OpenAI
from dotenv import load_dotenv

# Optional imports
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    print("pydub not available. Audio conversion may be limited.")

load_dotenv()

app = Flask(__name__)

# Create a directory to store audio files
if not os.path.exists("audio"):
    os.makedirs("audio")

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


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get-sample-text')
def get_sample_text():
    """Get a random sample text for reading"""
    return jsonify({'text': get_random_text()})


@app.route('/transcribe', methods=['POST'])
def transcribe():
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400

    audio_file = request.files['audio']
    original_text = request.form.get('original_text', '')

    timestamp = str(int(time.time()))

    # Save the original file (likely WebM format)
    original_filename = f"audio_{timestamp}.webm"
    original_path = os.path.join("audio", original_filename)
    audio_file.save(original_path)

    # Convert to WAV format for processing
    wav_filename = f"audio_{timestamp}.wav"
    wav_path = os.path.join("audio", wav_filename)

    try:
        # Try using pydub for audio conversion
        if PYDUB_AVAILABLE:
            audio = AudioSegment.from_file(original_path)
            audio = audio.set_frame_rate(16000).set_channels(1)
            audio.export(wav_path, format="wav")
            print(f"✓ Converted audio to WAV format")
        else:
            wav_path = original_path  # Use original if conversion fails
            print(f"⚠️ Using original audio file directly")
    except Exception as e:
        print(f"⚠️ Audio conversion failed: {e}")
        wav_path = original_path  # Use original as fallback

    audio_path = wav_path

    results = {}
    processing_times = {}
    accuracies = {}

    # OpenAI Whisper
    start_time = time.time()
    try:
        openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        with open(audio_path, "rb") as file:
            openai_transcription = openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=file
            )
        results['openai'] = openai_transcription.text
        processing_times['openai'] = round(time.time() - start_time, 2)
        accuracies['openai'] = calculate_accuracy(
            original_text, openai_transcription.text)
    except Exception as e:
        results['openai'] = f"Error: {str(e)}"
        processing_times['openai'] = 0
        accuracies['openai'] = 0

    # Groq Whisper Transcription
    start_time = time.time()
    try:
        groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        with open(audio_path, "rb") as file:
            groq_transcription = groq_client.audio.transcriptions.create(
                file=(os.path.basename(audio_path), file.read()),
                model="whisper-large-v3"
            )
        results['groq'] = groq_transcription.text
        processing_times['groq'] = round(time.time() - start_time, 2)
        accuracies['groq'] = calculate_accuracy(
            original_text, groq_transcription.text)
    except Exception as e:
        results['groq'] = f"Error: {str(e)}"
        processing_times['groq'] = 0
        accuracies['groq'] = 0

    # Deepgram STT
    start_time = time.time()
    try:
        deepgram_client = DeepgramClient(os.environ.get("DEEPGRAM_API_KEY"))
        with open(audio_path, 'rb') as file:
            buffer_data = file.read()
        payload = {'buffer': buffer_data}
        options = PrerecordedOptions(model="nova-2", smart_format=True)
        deepgram_response = deepgram_client.listen.prerecorded.v(
            "1").transcribe_file(payload, options)
        results['deepgram'] = deepgram_response['results']['channels'][0]['alternatives'][0]['transcript']
        processing_times['deepgram'] = round(time.time() - start_time, 2)
        accuracies['deepgram'] = calculate_accuracy(
            original_text, results['deepgram'])
    except Exception as e:
        results['deepgram'] = f"Error: {str(e)}"
        processing_times['deepgram'] = 0
        accuracies['deepgram'] = 0

    # Sherpa-ONNX (disabled in minimal version)
    results['sherpa_onnx'] = "Sherpa-ONNX disabled in minimal deployment version"
    processing_times['sherpa_onnx'] = 0
    accuracies['sherpa_onnx'] = 0

    # Clean up audio files
    try:
        os.remove(original_path)
    except:
        pass
    try:
        if wav_path != original_path:
            os.remove(wav_path)
    except:
        pass

    return jsonify({
        'results': results,
        'processing_times': processing_times,
        'accuracies': accuracies
    })


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
