import asyncio
import os
import webbrowser
import datetime
import urllib.request
import urllib.parse
import edge_tts
import pygame
import speech_recognition as sr
import sounddevice as sd
from google import genai
from google.genai import types

# 1. Paste your Gemini API Key inside the double quotes (" ") below
API_KEY = "Type your API key here"
client = genai.Client(api_key=API_KEY)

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

# 4. AI BRAIN function (Google Gemini + Free Instant Backup)
def ask_ai(question):
    config = types.GenerateContentConfig(
        system_instruction="Your name is Jordan. You are a highly intelligent, loyal, and sophisticated AI assistant built by your creator, whom you always address respectfully as 'Emperor'. Speak strictly in English with a cool, confident, Jarvis-like tone. Keep your answers crisp and concise (2 to 3 sentences max).",
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
    )
    # Try Google Gemini first
    for model_name in ["gemini-3.8-flash", "gemini-3.5-flash"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=question,
                config=config
            )
            return response.text
        except Exception:
            continue

    # Free instant backup AI if Google servers are busy
    try:
        prompt = f"Act like Jordan, a loyal and intelligent Jarvis-style AI assistant speaking strictly in English. Always address the user as 'Emperor'. Keep the reply concise in 2 sentences. Question: {question}"
        url = "https://pollinations.ai" + urllib.parse.quote(prompt)
        req = urllib.request.urlopen(url, timeout=10)
        return req.read().decode("utf-8")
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