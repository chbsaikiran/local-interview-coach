"""Speech-to-text using faster-whisper (local, CPU-friendly)."""

import numpy as np
from faster_whisper import WhisperModel

import config


class STT:
    def __init__(
        self,
        model_size: str = config.WHISPER_MODEL_SIZE,
        device: str = config.WHISPER_DEVICE,
        compute_type: str = config.WHISPER_COMPUTE_TYPE,
    ):
        self._model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio: np.ndarray) -> str:
        """Transcribe float32 audio array. Returns stripped text or empty string."""
        if audio.size == 0:
            return ""

        segments, _ = self._model.transcribe(
            audio,
            beam_size=5,
            language="en",
            vad_filter=True,           # skip silent gaps
            vad_parameters={"min_silence_duration_ms": 500},
        )
        return " ".join(seg.text for seg in segments).strip()
