# Jarvis AI Assistant

A voice-activated AI assistant inspired by JARVIS, featuring audio-only interaction through speech recognition and text-to-speech.

## Features

- 🎤 Real-time voice input capture
- 🗣️ Natural speech recognition
- 🤖 AI-powered conversational responses
- 🔊 High-quality text-to-speech output
- ⚡ Voice activation support
- 🔧 Configurable voice and model settings

## Requirements

- Python 3.8+
- Microphone for audio input
- Audio output device (speakers/headphones)

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

1. Copy `config/config.example.json` to `config/config.json`
2. Add your API keys and configure settings
3. Adjust voice parameters as needed

## Usage

```bash
python main.py
```

Say "Hey Jarvis" or your configured wake word to activate the assistant.

## Project Structure

```
jarvis-ai-assistant/
├── src/
│   ├── audio_input.py      # Audio capture and processing
│   ├── speech_to_text.py   # Speech recognition
│   ├── ai_model.py          # AI processing logic
│   ├── text_to_speech.py   # Voice synthesis
│   └── utils.py             # Helper functions
├── config/
│   └── config.json          # Configuration file
├── tests/                   # Unit tests
├── docs/                    # Documentation
├── main.py                  # Main application entry
└── requirements.txt         # Python dependencies
```

## License

MIT
