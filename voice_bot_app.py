import streamlit as st
import speech_recognition as sr
from gtts import gTTS
import sqlite3
import pandas as pd
import time
import datetime
import os
import json
import base64
from io import BytesIO
import google.generativeai as genai
from google.api_core.exceptions import InvalidArgument, NotFound
from dotenv import load_dotenv

# --- CONFIGURATION & SETUP ---
st.set_page_config(page_title="AI Voice Bot (Gemini Powered)", layout="wide")

# Load environment variables from .env file
load_dotenv()

# Database Setup (SQLite)
def init_db():
    conn = sqlite3.connect('bot_memory.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id TEXT PRIMARY KEY, name TEXT, balance REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  timestamp DATETIME, 
                  query_text TEXT, 
                  response_text TEXT, 
                  tool_used TEXT,
                  latency REAL)''')
    c.execute("INSERT OR IGNORE INTO users (user_id, name, balance) VALUES (?, ?, ?)", 
              ('101', 'Alice', 5400.50))
    conn.commit()
    conn.close()

init_db()

# --- TOOLS FOR GEMINI ---

def get_account_balance(user_id: str = "101"):
    """Retrieves account balance."""
    conn = sqlite3.connect('bot_memory.db')
    c = conn.cursor()
    c.execute("SELECT name, balance FROM users WHERE user_id=?", (user_id,))
    result = c.fetchone()
    conn.close()
    if result:
        return {"status": "success", "name": result[0], "balance": result[1], "currency": "USD"}
    else:
        return {"status": "error", "message": "User not found"}

# --- CORE SERVICE CLASS ---

class VoiceBotService:
    def __init__(self, model_name):
        self.db_path = 'bot_memory.db'
        self.recognizer = sr.Recognizer()
        self.api_key = os.getenv("GOOGLE_API_KEY")
        self.model_name = model_name
        
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.tools = [get_account_balance]
                self.model = genai.GenerativeModel(self.model_name, tools=self.tools)
            except Exception as e:
                st.sidebar.error(f"Config Error: {e}")
                self.model = None
        else:
            self.model = None

    def speech_to_text(self, audio_source, mode="file"):
        """
        Feature 1: STT using Google Web Speech API
        Modes: 'file' (Upload/Browser) or 'mic' (Local Device)
        """
        try:
            if mode == "file":
                with sr.AudioFile(audio_source) as source:
                    audio_data = self.recognizer.record(source)
            elif mode == "mic":
                # Use the specific device index passed as audio_source
                with sr.Microphone(device_index=audio_source) as source:
                    st.toast("Listening... Speak now!")
                    # Adjust for ambient noise to prevent recording silence
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    # Listen until silence is detected
                    audio_data = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            text = self.recognizer.recognize_google(audio_data)
            return text, None
        except sr.WaitTimeoutError:
            return "", "No speech detected (Timeout)"
        except sr.UnknownValueError:
            return "", "Could not understand audio"
        except sr.RequestError:
            return "", "API unavailable"
        except OSError as e:
            return "", f"Microphone Error: {e}. (Try installing pyaudio: pip install pyaudio)"
        except Exception as e:
            return "", str(e)

    def generate_response(self, user_query):
        """Feature 2 & 3: Response Generation (Gemini)"""
        if not self.model:
            return self._fallback_logic(user_query, "No API Key found in .env")

        try:
            chat = self.model.start_chat(enable_automatic_function_calling=True)
            response = chat.send_message(user_query)
            
            tool_used = "Gemini (General)"
            if chat.history:
                for part in chat.history:
                    if hasattr(part.parts[0], 'function_call') and part.parts[0].function_call:
                        tool_used = f"Gemini Tool: {part.parts[0].function_call.name}"
            
            return response.text, tool_used

        except NotFound:
            return self._fallback_logic(user_query, f"Model '{self.model_name}' not found.")
        except InvalidArgument as e:
            return self._fallback_logic(user_query, f"Invalid Argument: {e}")
        except Exception as e:
            return self._fallback_logic(user_query, str(e))

    def _fallback_logic(self, text, error_msg=None):
        """Free Simulation Mode (Fallback)"""
        text = text.lower()
        tool_used = "Rule-Based (Simulation)"
        if "balance" in text:
            data = get_account_balance("101")
            response = f"Simulated: Hello {data['name']}, your balance is ${data['balance']}."
            tool_used = "Rule-Based (Database)"
        else:
            response = "Simulated: I am offline. Please check your .env configuration."
        if error_msg: response += f"\n\n(System Error: {error_msg})"
        return response, tool_used

    def text_to_speech(self, text):
        """Feature 4: TTS using gTTS"""
        try:
            tts = gTTS(text=text, lang='en')
            fp = BytesIO()
            tts.write_to_fp(fp)
            return fp
        except Exception as e:
            st.error(f"TTS Error: {e}")
            return None

    def log_interaction(self, query, response, tool_used, latency):
        """Feature 6: Logging"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("INSERT INTO logs (timestamp, query_text, response_text, tool_used, latency) VALUES (?, ?, ?, ?, ?)",
                  (datetime.datetime.now(), query, response, tool_used, latency))
        conn.commit()
        conn.close()

# --- UI LAYOUT ---

st.sidebar.title("Configuration")

# 1. Model Selection
model_options = ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro", "Custom"]
model_selection = st.sidebar.selectbox("Select Model", model_options, index=0)
model_name = st.sidebar.text_input("Enter Model Name", value="gemini-2.5-flash") if model_selection == "Custom" else model_selection

# 2. Audio Source Selection
audio_source_mode = st.sidebar.radio("Audio Source", ["Web Browser (Default)", "Local Microphone (Device Select)"])

bot = VoiceBotService(model_name=model_name)

st.sidebar.title("Navigation")
mode = st.sidebar.radio("Go to:", ["Voice Bot Interaction", "Analytics Dashboard"])

if mode == "Voice Bot Interaction":
    st.title("🎙️ Voice Bot (Gemini Powered)")
    
    if not bot.api_key:
        st.warning("⚠️ No `GOOGLE_API_KEY` found. Check **.env**.")
    else:
        st.success(f"✅ Connected: {model_name}")
    
    tab1, tab2 = st.tabs(["🗣️ Voice Mode", "⌨️ Text Mode"])

    with tab1:
        # --- BROWSER MODE ---
        if audio_source_mode == "Web Browser (Default)":
            st.info("Use the browser recorder below. (Device selection is handled by your Browser Settings)")
            audio_value = st.audio_input("Record your voice")
            
            if audio_value:
                if st.button("Process Recording", key="browser_proc"):
                    start_time = time.time()
                    with st.spinner("Transcribing..."):
                        transcribed_text, error = bot.speech_to_text(audio_value, mode="file")
                    
                    if error:
                        st.error(error)
                    else:
                        st.success(f"You said: {transcribed_text}")
                        with st.spinner("Thinking..."):
                            response_text, tool_used = bot.generate_response(transcribed_text)
                            audio_fp = bot.text_to_speech(response_text)
                        
                        latency = round(time.time() - start_time, 2)
                        st.markdown(f"**Bot:** {response_text}")
                        st.caption(f"🔧 Logic: `{tool_used}`")
                        if audio_fp: st.audio(audio_fp, format='audio/mp3', autoplay=True)
                        bot.log_interaction(transcribed_text, response_text, tool_used, latency)

        # --- LOCAL MIC MODE ---
        else:
            st.info("Select a specific microphone connected to this computer.")
            try:
                # List Microphones
                mic_list = sr.Microphone.list_microphone_names()
                # Create a dictionary {Name: Index}
                mic_options = {f"{i}: {name}": i for i, name in enumerate(mic_list)}
                
                selected_mic_name = st.selectbox("Select Input Device", options=list(mic_options.keys()))
                selected_device_index = mic_options[selected_mic_name]
                
                if st.button("🔴 Start Recording (5s limit)"):
                    start_time = time.time()
                    with st.spinner("Listening via Local Mic..."):
                        transcribed_text, error = bot.speech_to_text(selected_device_index, mode="mic")
                    
                    if error:
                        st.error(error)
                    else:
                        st.success(f"You said: {transcribed_text}")
                        with st.spinner("Thinking..."):
                            response_text, tool_used = bot.generate_response(transcribed_text)
                            audio_fp = bot.text_to_speech(response_text)
                        
                        latency = round(time.time() - start_time, 2)
                        st.markdown(f"**Bot:** {response_text}")
                        st.caption(f"🔧 Logic: `{tool_used}`")
                        if audio_fp: st.audio(audio_fp, format='audio/mp3', autoplay=True)
                        bot.log_interaction(transcribed_text, response_text, tool_used, latency)
            
            except OSError:
                st.error("❌ `pyaudio` is not installed or no microphone found.")
                st.code("pip install pyaudio")

    with tab2:
        st.subheader("Text Chat")
        text_input = st.text_input("Type your message:")
        if st.button("Send") and text_input:
            start_time = time.time()
            with st.spinner("Thinking..."):
                response_text, tool_used = bot.generate_response(text_input)
                audio_fp = bot.text_to_speech(response_text)
            latency = round(time.time() - start_time, 2)
            st.markdown(f"**Bot:** {response_text}")
            st.caption(f"🔧 Logic: `{tool_used}`")
            if audio_fp: st.audio(audio_fp, format='audio/mp3', autoplay=True)
            bot.log_interaction(text_input, response_text, tool_used, latency)

elif mode == "Analytics Dashboard":
    st.title("📊 Analytics Dashboard")
    conn = sqlite3.connect('bot_memory.db')
    df = pd.read_sql_query("SELECT * FROM logs", conn)
    conn.close()
    if not df.empty:
        col1, col2 = st.columns(2)
        col1.metric("Total Interactions", len(df))
        col2.metric("Avg Latency", f"{df['latency'].mean():.2f}s")
        st.bar_chart(df['tool_used'].value_counts())
        st.dataframe(df.sort_values(by='timestamp', ascending=False).head(10))
    else:
        st.info("No data yet.")