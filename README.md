# Interview Prep Agent

A fully local, voice-first interview preparation tool. The agent asks you questions out loud, listens to your spoken answers, and gives feedback — no cloud APIs, no internet required after setup.

```
Ollama (llama3.1:8b)  ──▶  Kokoro TTS  ──▶  🔊 speakers
        ▲
        │
  faster-whisper  ◀──  energy VAD  ◀──  🎤 microphone
```

## Requirements

- macOS (Apple Silicon or Intel)
- Python 3.10+
- [Homebrew](https://brew.sh)
- ~6 GB free disk space (model weights)

## Setup

```bash
bash setup.sh
```

This installs: `portaudio`, `espeak-ng`, `ollama`, `uv`, pulls `llama3.1:8b`, creates a `.venv`, and installs all Python dependencies.

## Usage

```bash
source .venv/bin/activate
python main.py
```

You'll be prompted for the role and topic interactively. Or pass them as flags:

```bash
# Specific role and topic
python main.py --role "Senior Python Engineer" --topic "System Design, Python"

# Stop after 10 questions
python main.py --questions 10

# No microphone — type answers instead
python main.py --no-stt

# No spoken output — text only
python main.py --no-tts

# Use a different Ollama model
python main.py --model mistral:7b
```

During the session, say or type `exit` / `stop interview` to end early and get your performance summary.

## How it works

| Step | Component | Detail |
|------|-----------|--------|
| Question generation | Ollama `llama3.1:8b` | Full conversation history kept in context |
| Text → speech | Kokoro TTS (82M, ONNX) | Only the question is spoken; feedback shown as text |
| Speech → text | `faster-whisper` base | VAD filter skips silence; forced English |
| Voice activity | Energy-based VAD | Recording starts on sound, stops after 1.8 s of quiet |
| Fallback TTS | macOS `say` | Used automatically if Kokoro fails to load |

## Configuration

All tunables are in [config.py](config.py):

| Setting | Default | Notes |
|---------|---------|-------|
| `OLLAMA_MODEL` | `llama3.1:8b` | Any model from `ollama list` |
| `WHISPER_MODEL_SIZE` | `base` | `tiny` (faster) → `small`/`medium` (more accurate) |
| `ENERGY_THRESHOLD` | `0.008` | Raise to `0.015` in a noisy room |
| `SILENCE_DURATION` | `1.8` | Seconds of quiet before recording stops |
| `TTS_VOICE` | `af_heart` | Other Kokoro voices: `af_bella`, `am_adam`, `am_michael` |
| `TTS_SPEED` | `1.05` | Speech rate multiplier |

## Project structure

```
.
├── main.py         — CLI entry point and session loop
├── agent.py        — Ollama chat agent with history and summary
├── stt.py          — faster-whisper speech-to-text
├── tts.py          — Kokoro TTS with macOS `say` fallback
├── recorder.py     — microphone recording with energy VAD
├── config.py       — all settings in one place
├── requirements.txt
└── setup.sh        — one-command setup script
```
