# 🎤 AI Voice Assistant

A sophisticated AI-powered voice assistant that combines speech-to-text, natural language processing, and text-to-speech capabilities to create a seamless conversational experience. Built with Flask and modern web technologies, this assistant can understand your voice commands, process them through an LLM, and respond with natural-sounding speech.

![AI Voice Assistant Demo](https://img.shields.io/badge/Status-Active-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-2.0+-lightgrey)
![License](https://img.shields.io/badge/License-MIT-yellow)

## ✨ Features

### 🎯 Core Capabilities
- **Real-time Voice Recognition**: Convert speech to text using AssemblyAI's advanced transcription
- **Intelligent Conversations**: Process queries through Groq's Llama-3.3-70B model for contextual responses
- **Natural Voice Synthesis**: Generate human-like speech responses using Murf AI's TTS engine
- **Session Management**: Maintain conversation context across multiple interactions
- **Modern UI**: Sleek, responsive interface with real-time resource monitoring

### 🚀 Advanced Features
- **Multi-modal Input**: Support for both voice and text input
- **Audio Echo**: Transcribe and re-synthesize audio for testing
- **File Upload**: Process pre-recorded audio files
- **Resource Monitoring**: Real-time CPU and RAM usage display
- **Responsive Design**: Works seamlessly across desktop and mobile devices

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Flask Backend │    │   External APIs │
│   (HTML/CSS/JS) │◄──►│   (Python)      │◄──►│                 │
└─────────────────┘    └─────────────────┘    │ • AssemblyAI    │
                                              │ • Groq LLM      │
                                              │ • Murf AI TTS   │
                                              └─────────────────┘
```

### Technology Stack

#### Backend
- **Flask**: Lightweight web framework for API endpoints
- **Python 3.8+**: Core programming language
- **AssemblyAI**: High-accuracy speech-to-text transcription
- **Groq**: Fast LLM inference with Llama-3.3-70B model
- **Murf AI**: Natural-sounding text-to-speech synthesis

#### Frontend
- **HTML5**: Semantic markup structure
- **CSS3**: Modern styling with animations and responsive design
- **JavaScript (ES6+)**: Client-side interactivity and audio processing
- **Web Audio API**: Real-time audio recording and playback

#### Development Tools
- **python-dotenv**: Environment variable management
- **requests**: HTTP client for API communications

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Modern web browser with microphone access
- API keys for external services

### Step 1: Clone the Repository
```bash
git clone <repository-url>
cd murf-ai-voice-assistant
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Environment Configuration
Create a `.env` file in the root directory with your API keys:

```env
# Required API Keys
MURF_API_KEY=your_murf_api_key_here
ASSEMBLY_API_KEY=your_assemblyai_api_key_here
GROQ_API_KEY=your_groq_api_key_here

# Optional Configuration
FLASK_ENV=development
FLASK_DEBUG=True
```

### Step 5: Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 🔑 API Keys Setup

### 1. Murf AI (Text-to-Speech)
1. Visit [Murf AI](https://murf.ai/)
2. Sign up for an account
3. Navigate to API section
4. Generate your API key
5. Add to `.env` file as `MURF_API_KEY`

### 2. AssemblyAI (Speech-to-Text)
1. Visit [AssemblyAI](https://www.assemblyai.com/)
2. Create an account
3. Go to API Keys section
4. Copy your API key
5. Add to `.env` file as `ASSEMBLY_API_KEY`

### 3. Groq (LLM)
1. Visit [Groq](https://console.groq.com/)
2. Sign up for an account
3. Navigate to API Keys
4. Generate a new API key
5. Add to `.env` file as `GROQ_API_KEY`

## 🎮 Usage

### Basic Voice Interaction
1. Open the application in your browser
2. Grant microphone permissions when prompted
3. Click the microphone button to start recording
4. Speak your command or question
5. Click again to stop recording
6. Wait for the AI to process and respond

### Advanced Features
- **Session Management**: Each browser session maintains conversation context
- **File Upload**: Upload audio files for processing via `/upload` endpoint
- **Text Input**: Use the command input field for text-based queries
- **Audio Echo**: Test transcription and synthesis with `/tts/echo` endpoint

## 📁 Project Structure

```
murf-ai-voice-assistant/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables (create this)
├── uploads/              # Temporary audio file storage
├── templates/
│   └── index.html        # Main application interface
└── static/
    ├── css/
    │   └── styles.css    # Application styling
    ├── js/
    │   └── script.js     # Client-side functionality
    └── images/           # Static assets
```

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main application interface |
| `/generate` | POST | Text-to-speech generation |
| `/upload` | POST | File upload endpoint |
| `/transcribe/file` | POST | Audio file transcription |
| `/tts/echo` | POST | Transcribe and re-synthesize audio |
| `/llm/query` | POST | Process audio through LLM |
| `/agent/chat/<session_id>` | POST | Conversational AI with session management |

## 🎨 UI Features

### Visual Design
- **Dark Theme**: Modern dark interface with golden accents
- **Animated Microphone**: Pulsing animation during recording
- **Resource Monitoring**: Real-time CPU and RAM usage bars
- **Responsive Layout**: Adapts to different screen sizes
- **Smooth Transitions**: CSS animations for enhanced UX

### Interactive Elements
- **Recording Button**: Central microphone interface
- **Status Notifications**: Real-time feedback on system state
- **Resource Bars**: Visual representation of system performance

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production Deployment
For production deployment, consider using:
- **Gunicorn**: WSGI server for production
- **Nginx**: Reverse proxy and static file serving
- **Docker**: Containerization for consistent deployment

Example Docker setup:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

## 🔒 Security Considerations

- Store API keys securely in environment variables
- Implement rate limiting for API endpoints
- Add input validation for file uploads
- Use HTTPS in production
- Regularly update dependencies

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **AssemblyAI** for high-quality speech recognition
- **Groq** for fast LLM inference
- **Murf AI** for natural text-to-speech synthesis
- **Flask** community for the excellent web framework

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the API documentation for external services

---

**Built with ❤️ using cutting-edge AI technologies**

