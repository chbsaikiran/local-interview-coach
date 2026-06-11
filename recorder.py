"""Microphone recorder with energy-based voice activity detection."""

import queue
import threading
import numpy as np
import sounddevice as sd

import config


def record_until_silence(
    sample_rate: int = config.SAMPLE_RATE,
    energy_threshold: float = config.ENERGY_THRESHOLD,
    silence_duration: float = config.SILENCE_DURATION,
    speech_start_duration: float = config.SPEECH_START_DURATION,
    max_duration: float = config.MAX_RECORD_SECONDS,
) -> np.ndarray:
    """
    Block until the user speaks, then record until they go quiet.
    Returns float32 audio array at the given sample_rate.
    """
    chunk_ms = 50  # process audio in 50 ms windows
    chunk_size = int(sample_rate * chunk_ms / 1000)

    silence_chunks_needed = int(silence_duration * 1000 / chunk_ms)
    start_chunks_needed = int(speech_start_duration * 1000 / chunk_ms)
    max_chunks = int(max_duration * 1000 / chunk_ms)

    audio_q: queue.Queue = queue.Queue()

    def _callback(indata, frames, time, status):
        audio_q.put(indata.copy())

    collected: list[np.ndarray] = []
    recording = False
    silent_count = 0
    loud_count = 0

    print("🎤  Listening… speak when ready")

    with sd.InputStream(
        samplerate=sample_rate,
        channels=1,
        dtype="float32",
        blocksize=chunk_size,
        callback=_callback,
    ):
        while True:
            try:
                chunk = audio_q.get(timeout=2.0).flatten()
            except queue.Empty:
                break

            rms = float(np.sqrt(np.mean(chunk ** 2)))
            is_loud = rms > energy_threshold

            if not recording:
                if is_loud:
                    loud_count += 1
                else:
                    loud_count = max(0, loud_count - 1)

                if loud_count >= start_chunks_needed:
                    recording = True
                    silent_count = 0
                    print("🔴  Recording…")
            else:
                collected.append(chunk)

                if not is_loud:
                    silent_count += 1
                    if silent_count >= silence_chunks_needed:
                        break
                else:
                    silent_count = 0

                if len(collected) >= max_chunks:
                    print("⚠️  Max duration reached")
                    break

    if not collected:
        return np.array([], dtype=np.float32)

    return np.concatenate(collected)
