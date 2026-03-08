import speech_recognition as sr
from pydub import AudioSegment
import os

print("Testing speech recognition setup...")

# Check ffmpeg
try:
    from pydub.utils import which
    ffmpeg = which("ffmpeg")
    print(f"ffmpeg: {ffmpeg}")
except Exception as e:
    print(f"ffmpeg error: {e}")

# Check microphone
r = sr.Recognizer()
print("\nAvailable microphones:")
for i, name in enumerate(sr.Microphone.list_microphone_names()):
    print(f"  {i}: {name}")

print("\nTesting mic recording (say something)...")
with sr.Microphone() as source:
    r.adjust_for_ambient_noise(source)
    print("Say something now...")
    audio = r.listen(source, timeout=5)

try:
    text = r.recognize_google(audio)
    print(f"✅ Recognized: {text}")
except Exception as e:
    print(f"❌ Error: {e}")