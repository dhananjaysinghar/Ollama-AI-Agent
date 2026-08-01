import asyncio
import os
import subprocess
import tempfile

try:
    import edge_tts
except ImportError:
    edge_tts = None

VOICES = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "or": None,
}


def _say_fallback(text: str) -> None:
    try:
        subprocess.run(["say", text], check=False)
    except (FileNotFoundError, subprocess.SubprocessError):
        pass


def speak(text: str, language: str = "en") -> None:
    if not text.strip():
        return
    voice = VOICES.get(language, "en-IN-NeerjaNeural")
    if edge_tts is None or not voice:
        _say_fallback(text)
        return

    path = None
    try:
        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        asyncio.run(edge_tts.Communicate(text, voice).save(path))
        subprocess.run(["afplay", path], check=False)
    except Exception:
        _say_fallback(text)
    finally:
        if path and os.path.exists(path):
            os.remove(path)
