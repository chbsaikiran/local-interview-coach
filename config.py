OLLAMA_MODEL = "llama3.1:8b"
OLLAMA_HOST = "http://localhost:11434"

WHISPER_MODEL_SIZE = "base"   # tiny | base | small | medium
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"

SAMPLE_RATE = 16000            # Hz — required by Whisper and webrtcvad
ENERGY_THRESHOLD = 0.008       # RMS to detect speech start (lower = more sensitive)
SILENCE_DURATION = 1.8         # seconds of quiet before recording stops
SPEECH_START_DURATION = 0.25   # seconds of sound needed to trigger recording
MAX_RECORD_SECONDS = 120

TTS_VOICE = "af_heart"         # Kokoro voice ID (American Female)
TTS_SPEED = 1.05               # slightly faster than normal
