# Jarvis Assistant

A 100% offline, OS-level autonomous AI assistant built on a full-duplex audio pipeline.

## What Is Jarvis?

Jarvis runs entirely on your local machine — no cloud APIs, no telemetry. It listens for a wake word, transcribes your speech, reasons locally, and responds with synthesised voice. Think of it as a privacy-first, always-available desktop co-pilot.

## Phase 1 Scope — Ambient Senses

Phase 1 delivers the full-duplex audio pipeline:

- **Mic capture** — continuous low-latency audio via `sounddevice`
- **VAD** — Silero VAD filters silence, only passes speech frames
- **Wake word** — OpenWakeWord listens for "Jarvis"
- **STT** — Faster-Whisper transcribes detected speech offline
- **TTS** — Piper synthesises responses at near-realtime speed

---

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment config (edit values as needed)
copy .env.example .env     # Windows
# cp .env.example .env      # macOS / Linux
```

> **Note:** `.env` is git-ignored. Adjust `AUDIO_DEVICE_INDEX` to match your microphone (run `python -c "import sounddevice; print(sounddevice.query_devices())"` to list devices).

---

## Running

```bash
python src/main.py
```

Jarvis will begin listening immediately. Say **"Jarvis"** to trigger the wake word, then speak your request.

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `AUDIO_DEVICE_INDEX` | `0` | Microphone device index |
| `SAMPLE_RATE` | `16000` | Audio sample rate (Hz) |
| `CHUNK_MS` | `30` | Audio chunk size (ms) |
| `VAD_THRESHOLD` | `0.5` | Silero VAD confidence threshold |
| `WAKE_WORD` | `jarvis` | OpenWakeWord target keyword |
| `WHISPER_MODEL` | `base.en` | Faster-Whisper model variant |
| `PIPER_MODEL_PATH` | `data/models/en_US-lessac-medium.onnx` | Piper TTS ONNX model |

---

## Project Structure

```
jarvis-assistant/
├── config/             # Settings, YAML audio config, model profiles
├── src/
│   ├── audio/          # Phase 1: mic capture, VAD, wake word, STT, TTS
│   ├── brain/          # Phase 2: LLM reasoning (stub)
│   ├── document/       # Phase 3: RAG / document handling (stub)
│   ├── agents/         # Phase 4: autonomous agents (stub)
│   ├── skills/         # Phase 4: skill registry (stub)
│   ├── memory/         # Phase 5: memory layer (stub)
│   └── api/            # Phase 5: REST API (stub)
├── tests/
├── data/
│   ├── models/         # ONNX / model weights (git-ignored)
│   ├── vector_store/   # Embeddings (git-ignored)
│   └── database/       # SQLite / local DB (git-ignored)
├── .env                # Local env config (git-ignored)
├── requirements.txt
└── setup.py
```
