#!/usr/bin/env bash
set -e

echo "=== Interview Prep Agent — Setup ==="

# ── System dependencies ────────────────────────────────────────────────
echo ""
echo "1. Checking system dependencies…"

if ! command -v brew &>/dev/null; then
  echo "❌  Homebrew not found. Install from https://brew.sh then re-run."
  exit 1
fi

echo "   Installing portaudio (for sounddevice)…"
brew install portaudio 2>/dev/null || echo "   (already installed)"

echo "   Installing espeak-ng (required by Kokoro TTS)…"
brew install espeak-ng 2>/dev/null || echo "   (already installed)"

# ── Ollama ─────────────────────────────────────────────────────────────
echo ""
echo "2. Checking Ollama…"
if ! command -v ollama &>/dev/null; then
  echo "   Installing Ollama…"
  brew install ollama
fi

if ! ollama list 2>/dev/null | grep -q "llama3.1:8b"; then
  echo "   Pulling llama3.1:8b (this may take a while — ~5 GB)…"
  ollama pull llama3.1:8b
else
  echo "   llama3.1:8b already present ✓"
fi

# ── uv ─────────────────────────────────────────────────────────────────
echo ""
echo "3. Checking uv…"
if ! command -v uv &>/dev/null; then
  echo "   Installing uv…"
  brew install uv
fi

# ── Python environment ─────────────────────────────────────────────────
echo ""
echo "4. Setting up Python environment…"

if [ ! -d ".venv" ]; then
  uv venv .venv
  echo "   Created .venv"
fi

source .venv/bin/activate

echo "   Installing Python packages…"
uv pip install -r requirements.txt

echo ""
echo "=== Setup complete ==="
echo ""
echo "To start the agent:"
echo "  source .venv/bin/activate"
echo "  python main.py"
echo ""
echo "Options:"
echo "  --role 'Senior Python Engineer'   set the target role"
echo "  --topic 'System Design, Python'   set topics"
echo "  --no-stt                          use keyboard instead of mic"
echo "  --no-tts                          disable voice output"
echo "  --questions 10                    auto-stop after 10 questions"
