import os
import time
import tempfile
import random
import difflib
from quart import Quart, render_template, request, jsonify
import asyncio
from concurrent.futures import ThreadPoolExecutor
from groq import Groq
from deepgram import DeepgramClient, PrerecordedOptions
from openai import OpenAI
from dotenv import load_dotenv

# Optional imports
try:
    from mistralai.client import MistralClient
    MISTRAL_AVAILABLE = True
except ImportError:
    MISTRAL_AVAILABLE = False
    print("Mistral AI not installed. Install with: pip install mistralai")

# Import soundfile separately since it's used in multiple places
try:
    import soundfile as sf
    SOUNDFILE_AVAILABLE = True
except ImportError:
    SOUNDFILE_AVAILABLE = False
    print("soundfile not installed. Install with: pip install soundfile")

try:
    import sherpa_onnx
    import numpy as np
    SHERPA_AVAILABLE = True
except ImportError:
    SHERPA_AVAILABLE = False
    print("Sherpa-ONNX not installed. Install with: pip install sherpa-onnx numpy soundfile scipy")

load_dotenv()

app = Quart(__name__)
executor = ThreadPoolExecutor()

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

    """
    Climate change represents one of humanity's greatest challenges requiring immediate action. Rising global temperatures affect weather patterns, sea levels, and ecosystems worldwide. Scientists study atmospheric data to understand environmental impacts and develop mitigation strategies. International cooperation and sustainable practices are essential for protecting our planet for future generations.
    """.strip(),

    """
    The internet has fundamentally changed how we access and share information. Search engines provide instant answers to virtually any question. Online education platforms offer courses from world-renowned institutions. E-commerce has revolutionized shopping, allowing global marketplace access. However, digital literacy and cybersecurity awareness remain crucial for safe online navigation.
    """.strip(),

    """
    Quantum computing promises to solve complex problems beyond classical computer capabilities. These systems use quantum mechanics principles to process information in revolutionary ways. Potential applications include drug discovery, financial modeling, and cryptography. While still in early development stages, quantum computers may transform scientific research and technological innovation.
    """.strip()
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
        print("Sherpa-ONNX not available. Install dependencies first.")
        return None

    try:
        # Try the new offline model first
        model_dir = "sherpa_models/sherpa-onnx-zipformer-gigaspeech-2023-12-12"

        if os.path.exists(model_dir):
            # Use the proper offline model
            recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
                encoder=f"{model_dir}/encoder-epoch-30-avg-1.onnx",
                decoder=f"{model_dir}/decoder-epoch-30-avg-1.onnx",
                joiner=f"{model_dir}/joiner-epoch-30-avg-1.onnx",
                tokens=f"{model_dir}/tokens.txt",
            )
        else:
            # Fallback to streaming model (but disable it to avoid errors)
            old_model_dir = "sherpa_models/sherpa-onnx-streaming-zipformer-en-2023-06-26"
            if os.path.exists(old_model_dir):
                print("⚠️ Found streaming model, but it's incompatible. Run 'python setup_sherpa.py' to download proper offline model.")
                return None
            else:
                print(
                    "Sherpa-ONNX model not found. Run 'python setup_sherpa.py' to download models.")
                return None
        print("✓ Sherpa-ONNX model loaded successfully")
        return recognizer
    except Exception as e:
        print(f"Failed to load Sherpa-ONNX model: {e}")
        return None


sherpa_recognizer = init_sherpa_onnx()


@app.route('/')
async def index():
    return await render_template('index.html')


@app.route('/get-sample-text')
async def get_sample_text():
    """Get a random sample text for reading"""
    return jsonify({'text': get_random_text()})


def transcribe_openai(audio_path, original_text):
    try:
        openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        with open(audio_path, "rb") as file:
            openai_transcription = openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=file
            )
        text = openai_transcription.text
        return ('openai', text, calculate_accuracy(original_text, text))
    except Exception as e:
        return ('openai', f"Error: {str(e)}", 0)


def transcribe_groq(audio_path, original_text):
    try:
        groq_client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        with open(audio_path, "rb") as file:
            groq_transcription = groq_client.audio.transcriptions.create(
                file=(os.path.basename(audio_path), file.read()),
                model="whisper-large-v3"
            )
        text = groq_transcription.text
        return ('groq', text, calculate_accuracy(original_text, text))
    except Exception as e:
        return ('groq', f"Error: {str(e)}", 0)


def transcribe_deepgram(audio_path, original_text):
    try:
        deepgram_client = DeepgramClient(os.environ.get("DEEPGRAM_API_KEY"))
        with open(audio_path, 'rb') as file:
            buffer_data = file.read()
        payload = {'buffer': buffer_data}
        options = PrerecordedOptions(
            model="nova-2",
            smart_format=True,
            language="en"
        )
        deepgram_response = deepgram_client.listen.rest.v(
            "1").transcribe_file(payload, options)
        try:
            transcript = deepgram_response.results.channels[0].alternatives[0].transcript
        except (AttributeError, TypeError):
            transcript = deepgram_response['results']['channels'][0]['alternatives'][0]['transcript']
        return ('deepgram', transcript, calculate_accuracy(original_text, transcript))
    except Exception as e:
        return ('deepgram', f"Error: {str(e)}", 0)


def transcribe_sherpa(audio_path, original_text):
    try:
        if not SHERPA_AVAILABLE or not SOUNDFILE_AVAILABLE or not sherpa_recognizer:
            return ('sherpa_onnx', "Sherpa-ONNX not available.", 0)
        audio_data, sample_rate = sf.read(audio_path)
        if len(audio_data.shape) > 1:
            audio_data = audio_data[:, 0]
        if sample_rate != 16000:
            from scipy import signal
            audio_data = signal.resample(audio_data, int(
                len(audio_data) * 16000 / sample_rate))
        stream = sherpa_recognizer.create_stream()
        stream.accept_waveform(16000, audio_data.astype(np.float32))
        sherpa_recognizer.decode_stream(stream)
        text = stream.result.text
        return ('sherpa_onnx', text, calculate_accuracy(original_text, text))
    except Exception as e:
        return ('sherpa_onnx', f"Error: {str(e)}", 0)


@app.route('/transcribe', methods=['POST'])
async def transcribe():
    try:
        if 'audio' not in (await request.files):
            print("No audio file provided in request.")
            return jsonify({'error': 'No audio file provided'}), 400

        audio_file = (await request.files)['audio']
        original_text = (await request.form).get('original_text', '')

        timestamp = str(int(time.time()))
        original_filename = f"audio_{timestamp}.webm"
        original_path = os.path.join("audio", original_filename)
        await audio_file.save(original_path)

        wav_filename = f"audio_{timestamp}.wav"
        wav_path = os.path.join("audio", wav_filename)

        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_file(original_path)
            audio = audio.set_frame_rate(16000).set_channels(1)
            audio.export(wav_path, format="wav")
        except Exception as e:
            print(f"Audio conversion failed: {e}")
            wav_path = original_path

        audio_path = wav_path

        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(executor, transcribe_openai,
                                 audio_path, original_text),
            loop.run_in_executor(executor, transcribe_groq,
                                 audio_path, original_text),
            loop.run_in_executor(executor, transcribe_deepgram,
                                 audio_path, original_text),
            loop.run_in_executor(executor, transcribe_sherpa,
                                 audio_path, original_text)
        ]
        results_raw = await asyncio.gather(*tasks)

        results = {}
        accuracies = {}
        for name, text, acc in results_raw:
            results[name] = text
            accuracies[name] = acc

        # Clean up audio files
        try:
            os.remove(original_path)
        except Exception as e:
            print(f"Failed to remove original file: {e}")
        try:
            if wav_path != original_path:
                os.remove(wav_path)
        except Exception as e:
            print(f"Failed to remove wav file: {e}")

        return jsonify({
            'results': results,
            'accuracies': accuracies
        })
    except Exception as e:
        print(f"Error in /transcribe: {e}")
        return jsonify({'error': f'Failed to process recording: {e}'}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug)
