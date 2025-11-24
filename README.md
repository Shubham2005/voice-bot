# 🎙️ Intelligent Voice Bot for Customer Interaction

A full-stack AI Voice Assistant capable of handling customer queries in real-time. It leverages Google Gemini 2.5 Flash for high-speed intelligence, Google Speech-to-Text for transcription, and gTTS for voice synthesis.

## 📑 Table of Contents
- [Project Objective](#-project-objective)
- [Key Features](#-key-features)
- [Tech Stack](#-tech-stack)
- [Installation & Setup](#-installation--setup)
- [How to Use](#-how-to-use)
- [System Architecture](#-system-architecture)

## 🎯 Project Objective

To develop an intelligent voice bot capable of handling basic banking customer queries (e.g., balance checks, support) by integrating:

- **Speech-to-Text (STT)** for hearing.
- **Natural Language Understanding (NLU)** for thinking.
- **Text-to-Speech (TTS)** for speaking.
- **Backend Database** for retrieving real-time user data.

## ✨ Key Features

### 🗣️ 1. Multi-Mode Speech Recognition
- **Browser Mode**: Uses the native browser microphone API (via Streamlit) for easy testing on any device.
- **Local Mic Mode**: Connects directly to hardware microphones (via PyAudio) for high-fidelity input.

### 🧠 2. Advanced NLU with Gemini
- Powered by Google Gemini 2.5 Flash for ultra-low latency responses.
- **Function Calling**: The AI doesn't just chat; it intelligently queries a mock SQL database to fetch exact account details when asked "What is my balance?".

### 🔊 3. Auto-Playing Responses
- Generated text is instantly converted to speech.
- Audio plays automatically using Streamlit's native media player capabilities.

### 📊 4. Analytics Dashboard
- Visualizes interaction metrics (Latency, Intent usage).
- Logs every conversation for review.

## 🛠️ Tech Stack

| Component | Technology | Description |
|-----------|------------|-------------|
| Frontend | Streamlit | Interactive Web UI and Audio Recorder. |
| LLM | Google Gemini 2.5 Flash | Logic, Reasoning, and Tool Use. |
| STT | SpeechRecognition | Converts User Audio (.wav) to Text. |
| TTS | gTTS | Google Text-to-Speech for audio output. |
| Database | SQLite | Lightweight SQL DB for user data and logs. |

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Shubham2005/voice-bot
cd voice-bot
```
### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
**Note:** If you are on Linux/Mac, you may need to install portaudio for microphone support:

- **Mac**: `brew install portaudio`
- **Linux**: `sudo apt-get install python3-pyaudio`

### 3. Configure API Key

Create a `.env` file in the root directory and add your Google API key:
```bash
GOOGLE_API_KEY="AIzaSy......"
```
### 4. Run the Application
```bash
streamlit run voice_bot_app.py
```
## 🚀 How to Use

- **Select Model**: The app defaults to `gemini-2.5-flash` for the best balance of speed and cost.

- **Choose Audio Source**:
  - **Web Browser (Default)**: Click the microphone icon to record. Great for quick tests.
  - **Local Microphone**: Select your specific headset or mic from the dropdown for better quality.

- **Test Interactions**:
  - **Say**: "What is my account balance?" (Tests Database Tool)
  - **Say**: "Tell me a joke." (Tests General AI)

## 🧠 System Architecture

```mermaid
graph LR
    A[User Audio] -->|Microphone| B(Speech-to-Text)
    B -->|Text Query| C{Gemini 2.5 Flash}
    C -- "Function Call" --> D[(SQLite DB)]
    D -- "Account Data" --> C
    C -->|Final Response| E[Text-to-Speech]
    E -->|Audio Playback| F[User]
```
