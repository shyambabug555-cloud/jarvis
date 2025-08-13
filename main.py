import eel
import time
import speech_recognition as sr
import webbrowser
from gtts import gTTS
import os
from playsound import playsound
import urllib.parse
import requests
import re
import threading

# Global flag to track if song is playing
is_playing_song = False
stop_assistant = False  # flag to stop assistant

def speak(text):
    global is_playing_song
    if is_playing_song:
        # Song is playing, skip assistant voice to avoid overlap
        return
    print(f"Assistant: {text}")
    try:
        tts = gTTS(text=text, lang='hi')
        filename = "voice.mp3"
        tts.save(filename)
        playsound(filename)
        os.remove(filename)
    except Exception as e:
        print("TTS Error:", e)

def dummy_authenticate_face():
    time.sleep(2)
    return 1

def take_command():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 1
        audio = recognizer.listen(source)

    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language="hi-IN")
        print(f"You said: {query}")
        return query.lower()
    except Exception:
        speak("माफ़ कीजिये, मैं सुन नहीं पाया। कृपया दोबारा बोलें।")
        return None

def open_youtube_video(url):
    webbrowser.open(url)

def search_youtube(song_name):
    query = urllib.parse.quote(song_name)
    html = requests.get(f"https://www.youtube.com/results?search_query={query}").text
    video_ids = re.findall(r"watch\?v=(\S{11})", html)
    if video_ids:
        return f"https://www.youtube.com/watch?v={video_ids[0]}&autoplay=1"
    return None

def play_song(song_name):
    global is_playing_song
    try:
        video_url = search_youtube(song_name)
        if video_url:
            is_playing_song = True
            speak(f"{song_name} चला रहा हूँ")
            threading.Thread(target=open_youtube_video, args=(video_url,), daemon=True).start()

            def reset_flag():
                time.sleep(5)
                global is_playing_song
                is_playing_song = False

            threading.Thread(target=reset_flag, daemon=True).start()
        else:
            speak("कोई रिज़ल्ट नहीं मिला।")
    except Exception as e:
        is_playing_song = False
        speak("गाना चलाने में समस्या आई।")
        print(e)

def handle_command(command):
    global stop_assistant
    if "गूगल" in command or "google" in command or "ओपन गूगल" in command:
        speak("गूगल खोल रहा हूँ")
        webbrowser.open("https://www.google.com")

    elif "यूट्यूब" in command or "youtube" in command:
        speak("यूट्यूब खोल रहा हूँ")
        webbrowser.open("https://www.youtube.com")

    elif "गाना" in command or "play" in command or "सॉन्ग" in command or "चलाओ" in command:
        # remove keywords
        keywords = ["play", "चलाओ", "सॉन्ग", "song", "गाना"]
        song_name = command
        for word in keywords:
            song_name = song_name.replace(word, "")
        song_name = song_name.strip()
        if song_name:
            play_song(song_name)
        else:
            speak("कृपया गाने का नाम बताएं।")

    elif "श्याम बंद करो" in command or "stop" in command or "बंद करो" in command or "quit" in command:
        speak("अलविदा!")
        stop_assistant = True

    else:
        speak("माफ़ कीजिये, मैं ये काम अभी नहीं कर सकता।")

def start():
    global stop_assistant
    eel.init("frontend")

    @eel.expose
    def init():
        eel.hideLoader()
        speak("नमस्ते श्याम, आपका असिस्टेंट तैयार है")
        time.sleep(1)

        speak("Face Authentication शुरू कर रहा हूँ")
        time.sleep(1)

        if dummy_authenticate_face() == 1:
            speak("चेहरा पहचान लिया गया")
            eel.hideFaceAuth()
            time.sleep(0.5)
            eel.hideFaceAuthSuccess()
            speak("स्वागत है")
            eel.hideStart()

            while True:
                if stop_assistant:
                    break
                command = take_command()
                if command:
                    handle_command(command)
        else:
            speak("चेहरा नहीं पहचाना गया। कृपया दोबारा कोशिश करें।")

    eel.start("index.html", mode='chrome', block=True)

if __name__ == "__main__":
    start()
