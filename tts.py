"""Text-to-speech: Kokoro (local, high quality) with macOS `say` fallback."""

import subprocess
import numpy as np
import sounddevice as sd

import config

_KOKORO_SAMPLE_RATE = 24000


def _speak_kokoro(text: str) -> None:
    from kokoro import KPipeline  # lazy import — not available until pip install

    if not hasattr(_speak_kokoro, "_pipeline"):
        _speak_kokoro._pipeline = KPipeline(lang_code="a")

    pipeline = _speak_kokoro._pipeline
    for _, _, audio in pipeline(text, voice=config.TTS_VOICE, speed=config.TTS_SPEED):
        sd.play(audio, samplerate=_KOKORO_SAMPLE_RATE)
        sd.wait()


def _speak_macos(text: str) -> None:
    # Built-in macOS TTS — no dependencies required
    subprocess.run(["say", "-r", "175", text], check=True)


def speak(text: str) -> None:
    """Speak text aloud. Tries Kokoro first, falls back to macOS `say`."""
    try:
        _speak_kokoro(text)
    except Exception:
        try:
            _speak_macos(text)
        except Exception as e:
            # Last resort: silent failure (text is already on screen)
            print(f"[TTS unavailable: {e}]")
