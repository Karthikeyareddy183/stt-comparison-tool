# 🚀 Simple Deployment Guide

Quick guide to deploy your STT Model Comparison Tool for free.

## 🎯 Recommended: Render (Easiest)

### Steps:

1. **Push code to GitHub** (already done)
2. **Go to [render.com](https://render.com)**
3. **Click "New" → "Web Service"**
4. **Connect your GitHub repo**
5. **Configure settings**:
   - **Build Command**: `pip install -r requirements.txt && python setup_sherpa.py`
   - **Start Command**: `python app.py`
6. **Add Environment Variables**:
   ```
   OPENAI_API_KEY=your_openai_key
   GROQ_API_KEY=your_groq_key
   DEEPGRAM_API_KEY=your_deepgram_key
   ```
7. **Click "Create Web Service"**

### Benefits:

- ✅ Free tier available
- ✅ Automatic SSL
- ✅ GitHub integration
- ✅ Easy scaling

## 🐳 Alternative: Docker

```bash
# Build and run locally
docker build -t stt-comparison .
docker run -p 5000:5000 --env-file .env stt-comparison
```

## 🔧 Environment Variables Needed

```env
OPENAI_API_KEY=your_openai_key
GROQ_API_KEY=your_groq_key
DEEPGRAM_API_KEY=your_deepgram_key
```

## 🚨 Troubleshooting

**Build Issues**:

- Ensure Python 3.11+ is used
- Check that all API keys are set

**Runtime Issues**:

- Verify API keys are valid
- Check browser microphone permissions

---

**That's it!** Your STT comparison tool will be live and ready to use! 🎉
