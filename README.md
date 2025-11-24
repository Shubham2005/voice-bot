🎙️ Intelligent Voice Bot for Customer Interaction

A full-stack AI Voice Assistant built with Python and Streamlit, capable of handling customer queries in real-time using Google Gemini (LLM) for intelligence, Google Speech-to-Text for hearing, and gTTS for speaking.

🚀 Project Objective

Develop a voice bot capable of handling basic customer queries (specifically banking scenarios) leveraging NLP and Speech-to-Text/Text-to-Speech systems.

✨ Key Features

🗣️ Speech-to-Text (STT):

Browser Mode: Records audio directly from the browser (works on mobile/cloud).

Local Mic Mode: Connects to specific hardware microphones for high-fidelity local testing.

🧠 Natural Language Understanding (NLU):

Powered by Google Gemini 1.5 Flash (via google-generativeai).

Automatic Function Calling: The AI intelligently queries a mock SQL database to fetch real account balances when asked.

🔊 Text-to-Speech (TTS):

Converts AI text responses into audio automatically using Google Text-to-Speech (gTTS).

Auto-play: Responses play immediately after generation.

📊 Analytics Dashboard:

Tracks user interactions, intent usage, and latency metrics in a dedicated dashboard tab.

💾 Backend Integration:

Uses SQLite to mock a banking database (User Data & Transaction Logs).

🛠️ Tech Stack

Frontend: Streamlit

AI Model: Google Gemini 1.5 Flash / Pro

Audio Processing: SpeechRecognition, PyAudio

Data Handling: Pandas, SQLite

⚙️ Installation & Setup

1. Clone the Repository

git clone <your-repo-link>
cd <repo-name>


2. Install Dependencies

pip install -r requirements.txt


(Note: If you are on Linux/Mac, you might need to install portaudio for PyAudio support: sudo apt-get install python3-pyaudio or brew install portaudio).

3. Configure API Key

Create a .env file in the root directory and add your Google Gemini API key:

GOOGLE_API_KEY="AIzaSy......"


4. Run the Application

streamlit run voice_bot_app.py


🖥️ How to Use

Select Model: Choose gemini-2.5-flash (fastest) or gemini-1.5-pro (smarter) from the sidebar.

Choose Audio Source:

Web Browser: Recommended for quick testing. Click "Record", speak, and then click "Process Recording".

Local Microphone: Select your specific microphone device and record directly.

Ask Questions:

"What is my account balance?" (Triggers Database Tool)

"Who are you?" (General Chat)

"Tell me a joke about finance."

📊 Architecture

User Audio -> [SpeechRecognition] -> Text -> [Gemini LLM] <-> [SQLite DB] -> Response Text -> [gTTS] -> Audio Playback

Submitted as part of the AI Intern Project Assignment.