import asyncio
import os
import json
import webbrowser
import datetime
import urllib.request
import urllib.parse
import edge_tts
import pygame
import speech_recognition as sr
import sounddevice as sd
from dotenv import load_dotenv

# 1. Load API Key securely from .env file
env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path=env_path)
API_KEY = os.getenv("GEMINI_API_KEY")

# Bypass any broken Windows system proxy
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

# Deep, commanding English male voice
VOICE = "en-US-ChristopherNeural"
pygame.mixer.init()

# 2. Jordan's SPEAK function
async def speak(text):
    print(f"Jordan: {text}")
    clean_text = text.replace("*", "").replace("#", "")
    communicate = edge_tts.Communicate(clean_text, VOICE, rate="-10%", pitch="-8Hz")
    await communicate.save("temp_voice.mp3")
    pygame.mixer.music.load("temp_voice.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.unload()
    if os.path.exists("temp_voice.mp3"):
        os.remove("temp_voice.mp3")

# 3. Jordan's LISTEN function
def listen():
    recognizer = sr.Recognizer()
    fs = 16000
    seconds = 5

    print("\n🎤 Listening (5 sec)... Speak now, Emperor:")
    recording = sd.rec(int(seconds * fs), samplerate=fs, channels=1, dtype='int16')
    sd.wait()

    audio_data = sr.AudioData(recording.tobytes(), fs, 2)

    try:
        print("⏳ Processing...")
        command = recognizer.recognize_google(audio_data, language="en-US")
        print(f"Emperor: {command}")
        return command.lower()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        asyncio.run(speak("Please check your internet connection, Emperor."))
        return ""

# 4. AI BRAIN function (Clean Output)
def ask_ai(question):
    print("🧠 Thinking...")
    system_prompt = (
        "Your name is Jordan. You are a highly intelligent, loyal, and sophisticated AI assistant "
        "built by your creator, whom you always address respectfully as 'Emperor'. "
        "Speak strictly in English with a cool, confident, Jarvis-like tone. "
        "Keep your answers crisp and concise (2 to 3 sentences max)."
    )

    # Try Google Gemini directly
    if API_KEY:
        for model_name in ["gemini-3.8-flash", "gemini-3.5-flash"]:
            try:
                url = urllib.parse.urlunparse((
                    "https",
                    "://googleapis.com",
                    f"/v1beta/models/{model_name}:generateContent",
                    "",
                    f"key={API_KEY}",
                    ""
                ))
                payload = {
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"parts": [{"text": question}]}]
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with opener.open(req, timeout=5) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    return data["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                continue

    # Free instant backup AI
    try:
        prompt = f"Act like Jordan, a loyal and intelligent Jarvis-style AI assistant speaking strictly in English. Always address the user as 'Emperor'. Keep the reply concise in 2 sentences. Question: {question}"
        url = urllib.parse.urlunparse((
            "https",
            "text.pollinations.ai",
            "/" + urllib.parse.quote(prompt),
            "",
            "",
            ""
        ))
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with opener.open(req, timeout=10) as response:
            return response.read().decode("utf-8")
    except Exception:
        return "My servers are currently experiencing heavy traffic, Emperor. Please ask again."

# --- Main Loop ---
asyncio.run(speak("All systems online. I am Jordan. How may I serve you today, Emperor?"))

while True:
    query = listen()
    if query == "":
        continue

    if "open youtube" in query:
        asyncio.run(speak("Opening YouTube for you, Emperor."))
        webbrowser.open("https://youtube.com")

    elif "open google" in query:
        asyncio.run(speak("Opening Google, Emperor."))
        webbrowser.open("https://google.com")

    elif "time" in query:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        asyncio.run(speak(f"The current time is {current_time}, Emperor."))

    elif "exit" in query or "offline" in query or "bye" in query or "shutdown" in query:
        asyncio.run(speak("Systems going offline. Until next time, Emperor!"))
        break

    else:
        ai_reply = ask_ai(query)
        asyncio.run(speak(ai_reply))
