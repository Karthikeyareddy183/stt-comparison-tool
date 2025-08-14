# STT Model Comparison Tool 🎤

A comprehensive web application to test and compare different Speech-to-Text (STT) models in real-time. Record audio through your browser, read sample texts, and see transcription results with accuracy scores from multiple STT providers side-by-side.

## Supported STT Models

- **🤖 OpenAI Whisper-1** - High-quality transcription via OpenAI API
- **🚀 Groq Whisper-large-v3** - Fast Whisper processing via Groq API
- **🌊 Deepgram Nova-2** - Advanced STT with smart formatting
- **🦙 Sherpa ONNX** - Local offline STT processing

## Key Features

### 📖 Text Reading System

- **Sample text display** (~50 words each) for consistent testing
- **8 different sample texts** covering diverse topics:
  - Artificial Intelligence & Technology
  - Renewable Energy & Sustainability
  - Space Exploration & Science
  - Digital Communication & Society
  - Medical Advances & Healthcare
  - Climate Change & Environment
  - Internet & Information Access
  - Quantum Computing & Innovation
- **"Change Text" button** for switching between samples randomly
- **Accuracy calculation** comparing transcripts with original text (0-100%)

### 🎙️ Audio Recording & Processing

- **Real-time microphone recording** with browser audio capture
- **Audio visualization** with frequency analysis during recording
- **WebM to WAV conversion** for compatibility with all models
- **Automatic audio cleanup** after processing

### 📊 Results & Analytics

- **Accuracy scoring** with color-coded results:
  - 🟢 High (90%+) - Green
  - 🟡 Medium (70-89%) - Orange
  - 🔴 Low (<70%) - Red
- **Processing time tracking** for each model
- **Performance comparison charts** showing speed differences
- **Parallel processing** of all models simultaneously

### 🎨 Modern UI/UX

- **Responsive design** works on desktop and mobile
- **Real-time status updates** (Recording → Processing → Results)
- **Color-coded model cards** showing transcription status
- **Audio waveform visualization** during recording
- **Error handling** with graceful fallbacks

## Quick Setup

### Option 1: Quick Start (Recommended)

```bash
python quick_start.py
```

This interactive script will:

- Install basic requirements (OpenAI + Groq + Deepgram)
- Optionally install additional models (Sherpa-ONNX)
- Check your API keys configuration
- Start the application automatically

### Option 2: Manual Setup

1. **Install basic dependencies:**

```bash
pip install -r requirements.txt
```

2. **Configure API keys in `.env` file:**

```env
OPENAI_API_KEY=your_openai_api_key_here
GROQ_API_KEY=your_groq_api_key_here
DEEPGRAM_API_KEY=your_deepgram_api_key_here
```

3. **Optional - Install all models:**

```bash
pip install -r requirements-full.txt
python setup_sherpa.py  # Downloads offline models
```

4. **Run the application:**

```bash
python app.py
```

5. **Open browser:** `http://localhost:5000`

## Getting API Keys (Free Tiers Available)

### OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/)
2. Sign up and get $5 free credit for new accounts
3. Create an API key in the dashboard

### Groq API Key

1. Visit [Groq Console](https://console.groq.com/)
2. Sign up for free tier (very generous limits)
3. Create an API key instantly

### Deepgram API Key

1. Visit [Deepgram Console](https://console.deepgram.com/)
2. Sign up for free tier (includes $200 credit)
3. Create an API key and add to `.env` file

## How to Use

1. **📖 Read the displayed text** (~50 words, easy to read)
2. **🔄 Click "Change Text"** to get a different sample for variety
3. **🎙️ Click "Start Recording"** and read the text aloud clearly
4. **⏹️ Click "Stop Recording"** when finished
5. **📊 View results** from all models with:
   - Transcription text (what each model heard)
   - Processing time (speed comparison)
   - **Accuracy score** (how well it matched the original)
6. **🔄 Repeat** with different texts to thoroughly test model performance

## Deployment Options (Open Source)

### 🚀 Free Hosting Platforms

#### 1. **Railway** (Recommended)

```bash
# Install Railway CLI
npm install -g @railway/cli

# Deploy
railway login
railway init
railway up
```

- ✅ Free tier with 500 hours/month
- ✅ Automatic HTTPS
- ✅ Easy environment variables
- ✅ Git-based deployments

#### 2. **Render**

```bash
# Connect your GitHub repo to Render
# Add environment variables in dashboard
# Auto-deploys on git push
```

- ✅ Free tier available
- ✅ Automatic SSL
- ✅ Easy scaling

#### 3. **Heroku**

```bash
# Create Procfile
echo "web: python app.py" > Procfile

# Deploy
heroku create your-stt-app
git push heroku main
```

- ✅ Free tier (with limitations)
- ✅ Add-ons ecosystem
- ✅ Easy configuration

#### 4. **Fly.io**

```bash
# Install flyctl
flyctl launch
flyctl deploy
```

- ✅ Free allowances
- ✅ Global deployment
- ✅ Docker-based

#### 5. **Vercel** (Serverless)

```bash
npm i -g vercel
vercel
```

- ✅ Free tier
- ✅ Serverless functions
- ✅ Global CDN

### 🐳 Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements-full.txt .
RUN pip install -r requirements-full.txt

COPY . .
RUN python setup_sherpa.py

EXPOSE 5000
CMD ["python", "app.py"]
```

```bash
# Build and run
docker build -t stt-comparison .
docker run -p 5000:5000 --env-file .env stt-comparison
```

### ☁️ Cloud Platforms

#### **Google Cloud Run**

```bash
gcloud run deploy --source .
```

#### **AWS App Runner**

```bash
# Use apprunner.yaml configuration
```

#### **Azure Container Instances**

```bash
az container create --resource-group myResourceGroup --name stt-app
```

## Environment Variables for Deployment

```env
# Required API Keys
OPENAI_API_KEY=sk-...
GROQ_API_KEY=gsk_...
DEEPGRAM_API_KEY=...

# Optional
FLASK_ENV=production
PORT=5000
```

## Technical Architecture

### Backend (Python Flask)

- **Audio processing** with pydub and soundfile
- **Parallel API calls** to all STT services
- **Accuracy calculation** using difflib similarity
- **File handling** with automatic cleanup

### Frontend (Vanilla JavaScript)

- **MediaRecorder API** for browser audio capture
- **Canvas API** for real-time audio visualization
- **Fetch API** for async communication
- **Responsive CSS Grid** for modern layout

### Model Integration

- **OpenAI**: Whisper-1 model via REST API
- **Groq**: Whisper-large-v3 with fast inference
- **Deepgram**: Nova-2 model with smart formatting
- **Sherpa-ONNX**: Local offline processing (optional)

## File Structure

```
├── app.py                    # Main Flask application
├── requirements.txt          # Basic dependencies
├── requirements-full.txt     # All dependencies
├── setup_sherpa.py          # Sherpa-ONNX model downloader
├── quick_start.py           # Interactive setup script
├── .env                     # API keys configuration
├── templates/
│   └── index.html           # Main web interface
├── static/
│   ├── css/
│   │   └── style.css        # Modern styling
│   └── js/
│       └── app.js           # Frontend logic
├── audio/                   # Temporary audio storage
├── sherpa_models/           # Offline model files
└── test_*.py               # Testing utilities
```

## Performance Metrics

- **Accuracy Range**: 70-95% typical for clear speech
- **Processing Speed**: 1-5 seconds per model
- **Audio Quality**: 16kHz, mono, optimized for STT
- **Browser Support**: Modern browsers with MediaRecorder API

## Contributing

We welcome contributions! Here's how:

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
4. **Make** your changes and test thoroughly
5. **Commit** your changes (`git commit -m 'Add amazing feature'`)
6. **Push** to your branch (`git push origin feature/amazing-feature`)
7. **Open** a Pull Request

### Development Setup

```bash
git clone https://github.com/yourusername/stt-comparison-tool.git
cd stt-comparison-tool
pip install -r requirements-full.txt
python setup_sherpa.py
python app.py
```

## License

**MIT License** - This project is completely open source and free to use, modify, and distribute.

## Troubleshooting

### Common Issues

**Microphone Access**

- Enable microphone permissions in browser
- Use HTTPS in production (required for microphone access)
- Check browser compatibility (Chrome/Firefox recommended)

**API Errors**

- Verify API keys are correct in `.env` file
- Check API rate limits and quotas
- Ensure stable internet connection

**Audio Format Issues**

- App automatically converts WebM to WAV
- Requires `pydub` for audio conversion
- Install `ffmpeg` for better audio support

**Sherpa-ONNX Issues**

- Run `python setup_sherpa.py` to download models
- Requires ~100MB disk space for model files
- Optional - app works without it

## Browser Compatibility

- ✅ **Chrome 60+** (Recommended)
- ✅ **Firefox 55+** (Recommended)
- ✅ **Safari 11+**
- ✅ **Edge 79+**
- ❌ Internet Explorer (not supported)

## Performance Tips

- 🎯 **Use quiet environment** for better transcription accuracy
- 🗣️ **Speak clearly and at moderate pace**
- 🌐 **Ensure stable internet** for API-based models
- 🔒 **Use Sherpa-ONNX** for privacy-sensitive applications
- 📱 **Test on different devices** for best compatibility

---

## 🌟 **Ready to Compare STT Models?**

This tool helps you discover which Speech-to-Text model works best for your specific use case. Whether you need speed, accuracy, or offline processing, you can test them all side-by-side!

**Start testing:** `python app.py` → `http://localhost:5000`

**Deploy for free:** Choose any platform above and share with the world! 🚀

---

**Happy transcribing!** 🎤✨
