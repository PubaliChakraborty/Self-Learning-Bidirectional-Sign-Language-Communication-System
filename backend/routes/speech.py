import os
import tempfile
from io import BytesIO
from typing import Any, Dict

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from gtts import gTTS
import speech_recognition as sr

# Set ffmpeg paths explicitly before importing pydub
import pydub
pydub.AudioSegment.converter = r"C:\ffmpeg\bin\ffmpeg.exe"
pydub.AudioSegment.ffmpeg = r"C:\ffmpeg\bin\ffmpeg.exe"
pydub.AudioSegment.ffprobe = r"C:\ffmpeg\bin\ffprobe.exe"

from pydub import AudioSegment

router = APIRouter()


@router.post("/tts")
async def text_to_speech(payload: Dict[str, Any]):
    try:
        text = payload.get("text", "")
        language = payload.get("language", "en") or "en"
        if not isinstance(text, str) or not text.strip():
            raise HTTPException(status_code=400, detail="Text must not be empty.")
        tts = gTTS(text=text.strip(), lang=language)
        buffer = BytesIO()
        tts.write_to_fp(buffer)
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="audio/mpeg")
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@router.post("/stt")
async def speech_to_text(audio: UploadFile = File(...)) -> Dict[str, Any]:
    tmp_dir = tempfile.gettempdir()
    webm_path = os.path.join(tmp_dir, "input_audio.webm")
    wav_path = os.path.join(tmp_dir, "input_audio.wav")

    try:
        contents = await audio.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Empty audio file.")

        with open(webm_path, "wb") as f:
            f.write(contents)

        # Force ffmpeg paths at runtime
        from pydub.utils import get_prober_name
        import pydub.utils
        pydub.utils.get_prober_name = lambda: r"C:\ffmpeg\bin\ffprobe.exe"
        AudioSegment.converter = r"C:\ffmpeg\bin\ffmpeg.exe"
        AudioSegment.ffmpeg = r"C:\ffmpeg\bin\ffmpeg.exe"  
        AudioSegment.ffprobe = r"C:\ffmpeg\bin\ffprobe.exe"

        audio_segment = AudioSegment.from_file(webm_path, format="webm")
        audio_segment.export(wav_path, format="wav")

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)

        transcript = recognizer.recognize_google(audio_data)
        return {"transcript": transcript}

    except sr.UnknownValueError:
        return {"transcript": "", "error": "Speech could not be understood."}
    except sr.RequestError as e:
        return {"transcript": "", "error": str(e)}
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"STT ERROR: {str(e)}")
        print(traceback.format_exc())
        return JSONResponse(status_code=500, content={"transcript": "", "error": str(e)})
    finally:
        try:
            if os.path.exists(webm_path):
                os.remove(webm_path)
            if os.path.exists(wav_path):
                os.remove(wav_path)
        except OSError:
            pass
