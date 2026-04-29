import os
import webbrowser
import pyttsx3
from google.cloud import speech
import pyaudio
import speech_recognition as sr

def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

def listen_google_cloud():
    RATE = 16000
    CHUNK = int(RATE / 10)
    client = speech.SpeechClient()
    import wave
    import io

    import pyaudio
    audio = pyaudio.PyAudio()
    stream = audio.open(format=pyaudio.paInt16, channels=1, rate=RATE, input=True, frames_per_buffer=CHUNK)
    print("Listening...")

    frames = []
    for i in range(0, int(RATE / CHUNK * 4)):  # listen for 4 seconds
        data = stream.read(CHUNK)
        frames.append(data)
    stream.stop_stream()
    stream.close()
    audio.terminate()

    audio_content = b''.join(frames)
    audio_wav = io.BytesIO()
    wf = wave.open(audio_wav, 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(RATE)
    wf.writeframes(audio_content)
    wf.close()
    audio_wav.seek(0)

    audio = speech.RecognitionAudio(content=audio_wav.read())
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=RATE,
        language_code="en-US",
    )
    response = client.recognize(config=config, audio=audio)
    for result in response.results:
        print("You said:", result.alternatives[0].transcript)
        return result.alternatives[0].transcript
    return ""

def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)
    try:
        command = recognizer.recognize_google(audio)
        print(f"You said: {command}")
        return command
    except sr.UnknownValueError:
        speak("Sorry, I did not understand.")
        return ""
    except sr.RequestError:
        speak("Sorry, my speech service is down.")
        return ""

def open_website(url):
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "https://" + url
    webbrowser.open(url)
    speak("Opening website")

def search_web(query):
    import urllib.parse
    url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
    webbrowser.open(url)
    speak(f" {query}")

def main():
    speak("Assistant ready. Say a command.")
    while True:
        cmd = listen()
        if not cmd:
            continue
        text = cmd.lower().strip()
        if any(word in text for word in ("quit","exit","close","end","stop","terminate","shutdown")):
            speak("Goodbye.")
            break
        if text.startswith("open "):
            rest = text[len("open "):].strip()
            if "." in rest or rest.endswith("com") or rest.endswith("org") or rest.endswith("net"):
                open_website(rest)
            else:
                open_website(rest + ".com")
            continue
        if text.startswith("search "):
            query = text[len("search "):].strip()
            search_web(query)
            continue
        search_web(text)

if __name__ == "__main__":
    main()