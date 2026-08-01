import collections
import os
import select
import sys
import threading
import time

import numpy as np
import AVFoundation
import mlx_whisper

MODEL_REPO = os.getenv("WHISPER_MODEL", "mlx-community/whisper-base-mlx")
TARGET_RATE = 16000
VOICE_THRESHOLD = float(os.getenv("VOICE_THRESHOLD", "0.01"))
PARTIAL_EVERY = 2.5

LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "or": "Odia",
}


def _rms(samples: np.ndarray) -> float:
    if samples.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(samples ** 2)))


def _resample(pcm: np.ndarray, rate: float) -> np.ndarray:
    if rate == TARGET_RATE:
        return pcm
    decimate = int(round(rate / TARGET_RATE))
    trimmed = pcm.size - (pcm.size % decimate)
    return pcm[:trimmed].reshape(-1, decimate).mean(axis=1)


def _transcribe(pcm48: np.ndarray, language: str) -> str:
    pcm = _resample(pcm48, 48000.0)
    result = mlx_whisper.transcribe(
        pcm, language=language, path_or_hf_repo=MODEL_REPO
    )
    return result.get("text", "").strip()


def listen(
    language: str = "en",
    silence_timeout: float = 2.0,
    max_wait: float = 30.0,
    partial: bool = True,
) -> str:
    if language not in LANGUAGES:
        raise RuntimeError(f"Unsupported language: {language}")

    engine = AVFoundation.AVAudioEngine.alloc().init()
    node = engine.inputNode()
    fmt = node.outputFormatForBus_(0)
    rate = fmt.sampleRate()

    chunks = []
    energies = collections.deque(maxlen=25)
    lock = threading.Lock()
    spoken = threading.Event()

    def tap_handler(buffer, _when) -> None:
        frames = buffer.frameLength()
        channel = buffer.floatChannelData()[0]
        samples = np.fromiter(
            (channel[i] for i in range(frames)), dtype=np.float32, count=frames
        )
        with lock:
            chunks.append(samples)
            energies.append(_rms(samples))
            if _rms(samples) > VOICE_THRESHOLD:
                spoken.set()

    node.installTapOnBus_bufferSize_format_block_(0, 1024, fmt, tap_handler)
    engine.prepare()
    ok, err = engine.startAndReturnError_(None)
    if not ok:
        raise RuntimeError(f"Could not start microphone: {err}")

    print("Listening... stop for 2s or press Enter to finish.")
    start = time.time()
    last_voice = start
    last_partial = start

    while True:
        now = time.time()
        if select.select([sys.stdin], [], [], 0)[0]:
            line = sys.stdin.readline()
            if line:
                break

        with lock:
            recent_rms = max(energies) if energies else 0.0

        if spoken.is_set() and recent_rms > VOICE_THRESHOLD:
            last_voice = now

        if spoken.is_set() and now - last_voice >= silence_timeout:
            break
        if now - start > max_wait:
            break

        if (
            partial
            and now - last_partial >= PARTIAL_EVERY
            and now - start > 1.0
        ):
            with lock:
                snapshot = np.concatenate(chunks) if chunks else None
            if snapshot is not None and snapshot.size / rate > 1.0:
                last_partial = now
                text = _transcribe(snapshot, language)
                if text:
                    sys.stdout.write(f"\rYou: {text}   ")
                    sys.stdout.flush()

        time.sleep(0.1)

    node.removeTapOnBus_(0)
    engine.stop()

    with lock:
        if not chunks:
            raise RuntimeError("No audio captured")
        pcm = np.concatenate(chunks)

    sys.stdout.write("\r" + " " * 60 + "\r")
    if not spoken.is_set():
        raise RuntimeError("No speech detected")

    text = _transcribe(pcm, language)
    if not text:
        raise RuntimeError("No speech detected")
    return text


if __name__ == "__main__":
    print("Testing voice input...")
    print("Start speaking, then stop for 2 seconds when done.\n")
    print(listen())
