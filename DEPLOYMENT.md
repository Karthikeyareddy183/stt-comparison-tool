# 🚀 Deployment Guide

This guide covers multiple ways to deploy your STT Model Comparison Tool to various platforms for free.

## 📋 Pre-Deployment Checklist

1. **API Keys Ready**: Ensure you have API keys for OpenAI, Groq, and Deepgram
2. **Code Tested**: Run `python app.py` locally to verify everything works
3. **Git Repository**: Push your code to GitHub/GitLab for easy deployment

## 🌟 Recommended: Railway (Easiest)

Railway offers the simplest deployment with generous free tier.

### Steps:

1. **Install Railway CLI**:

   ```bash
   npm install -g @railway/cli
   ```

2. **Login and Deploy**:

   ```bash
   railway login
   railway init
   railway up
   ```

3. **Add Environment Variables** in Railway dashboard:

   - `OPENAI_API_KEY`
   - `GROQ_API_KEY`
   - `DEEPGRAM_API_KEY`

4. **Access your app** at the provided Railway URL

### Benefits:

- ✅ 500 hours/month free
- ✅ Automatic HTTPS
- ✅ Easy environment variables
- ✅ Git-based deployments

## 🎨 Render (Great for GitHub Integration)

Perfect for automatic deployments from GitHub.

### Steps:

1. **Push code to GitHub**
2. **Connect GitHub repo** to Render
3. **Configure build settings**:
   - Build Command: `pip install -r requirements-full.txt && python setup_sherpa.py`
   - Start Command: `python app.py`
4. **Add environment variables** in Render dashboard
5. **Deploy automatically** on git push

### Benefits:

- ✅ Free tier available
- ✅ Automatic SSL
- ✅ GitHub integration
- ✅ Easy scaling

## 🐳 Docker Deployment

Use the included Dockerfile for containerized deployment.

### Local Docker:

```bash
# Build image
docker build -t stt-comparison .

# Run container
docker run -p 5000:5000 --env-file .env stt-comparison
```

### Docker Compose:

```yaml
# docker-compose.yml
version: "3.8"
services:
  stt-app:
    build: .
    ports:
      - "5000:5000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - GROQ_API_KEY=${GROQ_API_KEY}
      - DEEPGRAM_API_KEY=${DEEPGRAM_API_KEY}
    volumes:
      - ./audio:/app/audio
```

## ☁️ Cloud Platform Options

### Google Cloud Run

```bash
# Deploy directly from source
gcloud run deploy --source . --platform managed --region us-central1
```

### AWS App Runner

1. Create `apprunner.yaml`:

```yaml
version: 1.0
runtime: python3
build:
  commands:
    build:
      - pip install -r requirements-full.txt
      - python setup_sherpa.py
run:
  runtime-version: 3.11
  command: python app.py
  network:
    port: 5000
    env: PORT
```

### Azure Container Instances

```bash
az container create \
  --resource-group myResourceGroup \
  --name stt-app \
  --image your-registry/stt-comparison \
  --ports 5000
```

## 🔧 Environment Variables

All platforms need these environment variables:

```env
# Required API Keys
OPENAI_API_KEY=sk-proj-...
GROQ_API_KEY=gsk_...
DEEPGRAM_API_KEY=...

# Optional Configuration
FLASK_ENV=production
PORT=5000
```

## 🌐 Custom Domain Setup

### Railway:

1. Go to Railway dashboard
2. Click on your service
3. Go to "Settings" → "Domains"
4. Add your custom domain

### Render:

1. Go to Render dashboard
2. Select your service
3. Go to "Settings" → "Custom Domains"
4. Add your domain and configure DNS

## 📊 Monitoring & Logs

### Railway:

- View logs in dashboard
- Built-in metrics
- Automatic health checks

### Render:

- Real-time logs in dashboard
- Performance metrics
- Automatic restarts

### Docker:

```bash
# View logs
docker logs container-name

# Monitor resources
docker stats container-name
```

## 🔒 Security Best Practices

1. **Environment Variables**: Never commit API keys to git
2. **HTTPS**: All platforms provide automatic HTTPS
3. **Rate Limiting**: Consider adding rate limiting for production
4. **CORS**: Configure CORS if needed for cross-origin requests

## 🚨 Troubleshooting

### Common Issues:

**Build Failures**:

- Check Python version (use 3.11)
- Verify requirements.txt is complete
- Ensure sufficient memory for Sherpa model download

**Runtime Errors**:

- Check environment variables are set
- Verify API keys are valid
- Check logs for specific error messages

**Audio Issues**:

- Ensure pydub is installed
- Check if ffmpeg is available (included in Docker)
- Verify browser permissions for microphone

### Platform-Specific Issues:

**Railway**:

- Check build logs in dashboard
- Verify port configuration (Railway auto-detects)
- Ensure environment variables are set

**Render**:

- Check build command is correct
- Verify start command
- Check resource limits

**Docker**:

- Ensure port mapping is correct
- Check container logs
- Verify volume mounts if needed

## 💡 Performance Optimization

1. **Sherpa Models**: Optional for faster deployments
2. **Audio Cleanup**: Automatic cleanup prevents disk space issues
3. **Parallel Processing**: Already optimized for concurrent API calls
4. **Caching**: Consider adding Redis for session caching

## 📈 Scaling Considerations

- **API Rate Limits**: Monitor usage across all STT providers
- **Concurrent Users**: Test with multiple simultaneous users
- **Storage**: Audio files are automatically cleaned up
- **Memory**: Sherpa models require additional memory

## 🎯 Production Checklist

- [ ] API keys configured
- [ ] HTTPS enabled
- [ ] Custom domain set up (optional)
- [ ] Monitoring configured
- [ ] Error tracking enabled
- [ ] Performance tested
- [ ] Security reviewed
- [ ] Backup strategy planned

---

## 🚀 Quick Deploy Commands

### Railway:

```bash
railway login && railway init && railway up
```

### Heroku:

```bash
heroku create your-app-name && git push heroku main
```

### Fly.io:

```bash
flyctl launch && flyctl deploy
```

### Vercel:

```bash
vercel --prod
```

Choose the platform that best fits your needs and deploy your STT comparison tool to share with the world! 🌍
