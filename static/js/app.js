class STTComparison {
  constructor() {
    this.isRecording = false;
    this.mediaRecorder = null;
    this.audioChunks = [];
    this.audioContext = null;
    this.analyser = null;
    this.microphone = null;
    this.dataArray = null;

    this.initializeElements();
    this.setupEventListeners();
    this.setupAudioVisualization();
  }

  initializeElements() {
    this.recordButton = document.getElementById("recordButton");
    this.recordingStatus = document.getElementById("recordingStatus");
    this.processingStatus = document.getElementById("processingStatus");
    this.visualizer = document.getElementById("visualizer");
    this.canvasContext = this.visualizer.getContext("2d");
    this.changeTextButton = document.getElementById("changeTextButton");
    this.sampleText = document.getElementById("sampleText");
    this.currentText = "";

    // Model result elements
    this.modelElements = {
      openai: {
        text: document.getElementById("openai-text"),
        time: document.getElementById("openai-time"),
        accuracy: document.getElementById("openai-accuracy"),
        card: document.getElementById("openai-card"),
      },
      groq: {
        text: document.getElementById("groq-text"),
        time: document.getElementById("groq-time"),
        accuracy: document.getElementById("groq-accuracy"),
        card: document.getElementById("groq-card"),
      },
      deepgram: {
        text: document.getElementById("deepgram-text"),
        time: document.getElementById("deepgram-time"),
        accuracy: document.getElementById("deepgram-accuracy"),
        card: document.getElementById("deepgram-card"),
      },
      sherpa_onnx: {
        text: document.getElementById("sherpa-text"),
        time: document.getElementById("sherpa-time"),
        accuracy: document.getElementById("sherpa-accuracy"),
        card: document.getElementById("sherpa-card"),
      },
    };
  }

  setupEventListeners() {
    this.recordButton.addEventListener("click", () => {
      if (this.isRecording) {
        this.stopRecording();
      } else {
        this.startRecording();
      }
    });

    this.changeTextButton.addEventListener("click", () => {
      this.loadNewSampleText();
    });

    // Load initial sample text
    this.loadNewSampleText();
  }

  async setupAudioVisualization() {
    try {
      this.audioContext = new (window.AudioContext ||
        window.webkitAudioContext)();
      this.analyser = this.audioContext.createAnalyser();
      this.analyser.fftSize = 256;
      this.dataArray = new Uint8Array(this.analyser.frequencyBinCount);
    } catch (error) {
      console.warn("Audio visualization not available:", error);
    }
  }

  async startRecording() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          sampleRate: 44100,
        },
      });

      this.mediaRecorder = new MediaRecorder(stream, {
        mimeType: "audio/webm;codecs=opus",
      });

      this.audioChunks = [];

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        this.processRecording();
      };

      // Setup audio visualization
      if (this.audioContext && this.analyser) {
        this.microphone = this.audioContext.createMediaStreamSource(stream);
        this.microphone.connect(this.analyser);
        this.visualizeAudio();
      }

      this.mediaRecorder.start();
      this.updateUIForRecording(true);
    } catch (error) {
      console.error("Error starting recording:", error);
      alert("Error accessing microphone. Please check permissions.");
    }
  }

  stopRecording() {
    if (this.mediaRecorder && this.mediaRecorder.state !== "inactive") {
      this.mediaRecorder.stop();

      // Stop all tracks
      this.mediaRecorder.stream.getTracks().forEach((track) => track.stop());

      this.updateUIForRecording(false);
    }
  }

  updateUIForRecording(recording) {
    this.isRecording = recording;

    if (recording) {
      this.recordButton.innerHTML =
        '<span class="btn-text">⏹️ Stop Recording</span>';
      this.recordButton.classList.add("recording");
      this.recordingStatus.classList.remove("hidden");
      this.clearResults();
    } else {
      this.recordButton.innerHTML =
        '<span class="btn-text">🎙️ Start Recording</span>';
      this.recordButton.classList.remove("recording");
      this.recordingStatus.classList.add("hidden");
    }
  }

  visualizeAudio() {
    if (!this.isRecording || !this.analyser) return;

    requestAnimationFrame(() => this.visualizeAudio());

    this.analyser.getByteFrequencyData(this.dataArray);

    const canvas = this.visualizer;
    const ctx = this.canvasContext;
    const width = canvas.width;
    const height = canvas.height;

    ctx.clearRect(0, 0, width, height);

    const barWidth = (width / this.dataArray.length) * 2;
    let x = 0;

    for (let i = 0; i < this.dataArray.length; i++) {
      const barHeight = (this.dataArray[i] / 255) * height * 0.8;

      const gradient = ctx.createLinearGradient(
        0,
        height - barHeight,
        0,
        height
      );
      gradient.addColorStop(0, "#667eea");
      gradient.addColorStop(1, "#764ba2");

      ctx.fillStyle = gradient;
      ctx.fillRect(x, height - barHeight, barWidth, barHeight);

      x += barWidth + 1;
    }
  }

  async processRecording() {
    this.processingStatus.classList.remove("hidden");
    this.setAllModelsProcessing();

    try {
      const audioBlob = new Blob(this.audioChunks, { type: "audio/webm" });
      const formData = new FormData();
      formData.append("audio", audioBlob, "recording.webm");
      formData.append("original_text", this.currentText);

      const response = await fetch("/transcribe", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      this.displayResults(data);
    } catch (error) {
      console.error("Error processing recording:", error);
      this.displayError("Failed to process recording. Please try again.");
    } finally {
      this.processingStatus.classList.add("hidden");
    }
  }

  setAllModelsProcessing() {
    Object.keys(this.modelElements).forEach((model) => {
      const elements = this.modelElements[model];
      elements.card.classList.add("processing");
      elements.text.innerHTML = '<div class="loading"></div> Processing...';
      elements.time.textContent = "";
      if (elements.accuracy) elements.accuracy.textContent = "";
    });
  }

  displayResults(data) {
    const { results, processing_times, accuracies } = data;

    Object.keys(this.modelElements).forEach((model) => {
      const elements = this.modelElements[model];
      const result = results[model];
      const time = processing_times[model];
      const accuracy = accuracies[model];

      elements.card.classList.remove("processing");

      if (result && !result.startsWith("Error:")) {
        elements.card.classList.add("success");
        elements.text.textContent = result;
        elements.time.textContent = `${time}s`;

        if (elements.accuracy && accuracy !== undefined) {
          elements.accuracy.textContent = `${accuracy}%`;
          elements.accuracy.classList.remove("low", "medium", "high");

          if (accuracy >= 90) {
            elements.accuracy.classList.add("high");
          } else if (accuracy >= 70) {
            elements.accuracy.classList.add("medium");
          } else {
            elements.accuracy.classList.add("low");
          }
        }
      } else {
        elements.card.classList.add("error");
        elements.text.textContent = result || "No result";
        elements.time.textContent = time ? `${time}s` : "Failed";
        if (elements.accuracy) elements.accuracy.textContent = "0%";
      }
    });

    this.updatePerformanceChart(processing_times);
  }

  displayError(message) {
    Object.keys(this.modelElements).forEach((model) => {
      const elements = this.modelElements[model];
      elements.card.classList.remove("processing");
      elements.card.classList.add("error");
      elements.text.textContent = message;
      elements.time.textContent = "Failed";
    });
  }

  clearResults() {
    Object.keys(this.modelElements).forEach((model) => {
      const elements = this.modelElements[model];
      elements.card.classList.remove("processing", "success", "error");
      elements.text.textContent = "Ready to transcribe...";
      elements.time.textContent = "";
      if (elements.accuracy) elements.accuracy.textContent = "";
    });
  }

  async loadNewSampleText() {
    try {
      const response = await fetch("/get-sample-text");
      const data = await response.json();
      this.currentText = data.text;
      this.sampleText.textContent = this.currentText;
      this.clearResults();
    } catch (error) {
      console.error("Error loading sample text:", error);
      this.sampleText.textContent =
        "Error loading sample text. Please try again.";
    }
  }

  updatePerformanceChart(processingTimes) {
    const canvas = document.getElementById("chartCanvas");
    const ctx = canvas.getContext("2d");

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const models = Object.keys(processingTimes);
    const times = Object.values(processingTimes);
    const maxTime = Math.max(...times.filter((t) => t > 0));

    if (maxTime === 0) return;

    const barWidth = (canvas.width / models.length) * 0.8;
    const barSpacing = (canvas.width / models.length) * 0.2;
    const maxBarHeight = canvas.height * 0.7;

    models.forEach((model, index) => {
      const time = times[index];
      if (time <= 0) return;

      const barHeight = (time / maxTime) * maxBarHeight;
      const x = index * (barWidth + barSpacing) + barSpacing / 2;
      const y = canvas.height - barHeight - 50;

      // Draw bar
      const gradient = ctx.createLinearGradient(0, y, 0, y + barHeight);
      gradient.addColorStop(0, "#667eea");
      gradient.addColorStop(1, "#764ba2");

      ctx.fillStyle = gradient;
      ctx.fillRect(x, y, barWidth, barHeight);

      // Draw model name
      ctx.fillStyle = "#333";
      ctx.font = "12px Arial";
      ctx.textAlign = "center";
      ctx.fillText(
        model.replace("_", " "),
        x + barWidth / 2,
        canvas.height - 30
      );

      // Draw time
      ctx.fillStyle = "#666";
      ctx.font = "10px Arial";
      ctx.fillText(`${time}s`, x + barWidth / 2, canvas.height - 15);
    });

    // Draw title
    ctx.fillStyle = "#333";
    ctx.font = "bold 16px Arial";
    ctx.textAlign = "center";
    ctx.fillText("Processing Time Comparison", canvas.width / 2, 25);
  }
}

// Initialize the application when DOM is loaded
document.addEventListener("DOMContentLoaded", () => {
  new STTComparison();
});
