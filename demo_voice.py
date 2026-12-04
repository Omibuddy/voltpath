"""Driver voice note -> Groq Whisper -> text. The audio is synthetic (macOS `say`)."""
import os
import subprocess
import tempfile

from dotenv import load_dotenv
from groq import Groq

load_dotenv()
NOTE = "This is claim C three. I had a front collision, the airbag deployed, and the car is electric."
with tempfile.TemporaryDirectory() as folder:
    aiff, wav = f"{folder}/note.aiff", f"{folder}/note.wav"
    subprocess.run(["say", "-o", aiff, NOTE], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", aiff, "-ar", "16000", wav], check=True)
    with open(wav, "rb") as audio:
        text = Groq(api_key=os.environ["GROQ_API_KEY"]).audio.transcriptions.create(
            file=audio, model="whisper-large-v3-turbo").text
print("transcript:", text)
