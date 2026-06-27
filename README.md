# 🚗 AutoSonic IQ: Edge-AI Automotive Diagnostic Assistant

**AutoSonic IQ** is an integrated, edge-based AI platform for voice-controlled vehicle diagnostics, visual damage detection, predictive maintenance, and automated literature search for automotive engineers.

## ✨ Features

- 🎤 **Voice-Controlled Diagnostics** - Hands-free vehicle health queries using Vosk STT
- 📷 **Visual Damage Detection** - YOLOv8-based detection of dents, scratches, cracks, and more
- 🔧 **Predictive Maintenance** - Early warning system for component failures
- 📚 **Literature Search** - Automated arXiv and academic paper retrieval
- 🚗 **Vehicle Status Dashboard** - Real-time health monitoring
- 🔒 **Privacy-First Edge AI** - All processing runs locally, no cloud dependency

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.11+ |
| Speech Recognition | Vosk (offline), SpeechRecognition |
| Text-to-Speech | pyttsx3 |
| Computer Vision | Ultralytics YOLOv8, OpenCV |
| UI Framework | Tkinter, Streamlit |
| Literature Search | arXiv API, Scholarly |
| Audio Processing | PyAudio |
| Data Visualization | Matplotlib, Seaborn |

## 📋 Prerequisites

- Python 3.11 or higher
- pip
- Git
- Microphone (for voice commands)
- Webcam or images (for visual detection)

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Priyuan/autosonic-iq.git
cd autosonic-iq