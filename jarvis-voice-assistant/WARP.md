# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Common Commands

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Windows-specific: If PyAudio installation fails
pip install pipwin
pipwin install pyaudio

# Configure environment
cp .env.example .env
# Then edit .env and add your OpenAI API key
```

### Running the Application
```bash
# Start JARVIS
python jarvis.py

# Exit commands: say "exit", "quit", "goodbye", or "shut down"
```

### Development
This project has no automated tests or linting configured. When making changes, manually test by running the application and interacting via voice.

## Architecture

This is a modular voice-activated AI assistant that orchestrates three core systems through a simple pipeline architecture.

### Core Pipeline
The main `Jarvis` class (jarvis.py) coordinates a sequential listen-think-speak cycle:
1. **Listen**: `VoiceRecognition` captures and transcribes voice input via microphone
2. **Think**: `ChatGPTInterface` sends transcribed text to OpenAI API and receives a response formatted in JARVIS personality
3. **Speak**: `TextToSpeech` converts the response to spoken audio output

### Module Structure
```
src/
├── config.py              # Environment variable loading (requires OPENAI_API_KEY in .env)
├── voice_recognition.py   # Speech-to-text using Google's speech recognition API
├── chatgpt_interface.py   # OpenAI GPT-4 integration with JARVIS system prompt
└── text_to_speech.py      # Text-to-speech with British voice selection
```

### Key Implementation Details

**Voice Recognition** (`voice_recognition.py`):
- Uses Google's free speech recognition service (requires internet)
- Calibrates for ambient noise on startup
- Configured with 5-second timeout and 10-second phrase limit
- Returns `None` on recognition failure (handled gracefully by main loop)

**ChatGPT Interface** (`chatgpt_interface.py`):
- Maintains conversation history (last 10 exchanges) for context
- Uses GPT-4 model with temperature=0.8, max_tokens=150
- System prompt defines JARVIS personality: British, formal, witty, addresses user as "sir"
- `reset_conversation()` method available but not currently used in main loop

**Text-to-Speech** (`text_to_speech.py`):
- Auto-selects British-accented voice if available (searches for 'david', 'george', 'daniel', 'alex')
- Configured at 170 WPM speech rate and 0.9 volume
- Exposes `set_rate()` and `set_volume()` for runtime adjustments
- `list_voices()` utility available for debugging voice selection

### State Management
- Conversation history is maintained in `ChatGPTInterface.conversation_history`
- No persistent storage - all state is lost when application exits
- No session management or multi-user support

### External Dependencies
- **OpenAI API**: GPT-4 model costs apply per token
- **Google Speech Recognition**: Free tier, sends audio data to Google servers
- **System TTS Engine**: Uses OS-native voices (pyttsx3)

### Configuration Points
To modify AI behavior, edit `src/chatgpt_interface.py`:
- Line 60: Change model from `gpt-4` to `gpt-3.5-turbo` for cheaper/faster responses
- Line 62: Adjust `max_tokens` for longer/shorter responses (default: 150)
- Line 63: Adjust `temperature` for more/less creative responses (default: 0.8)
- Line 20-34: Modify `system_prompt` to change personality

To modify voice settings, edit `src/text_to_speech.py`:
- Line 46: Adjust speech rate (default: 170 WPM)
- Line 49: Adjust volume (default: 0.9)

To modify voice recognition settings, edit `src/voice_recognition.py`:
- Line 33: Adjust `timeout` and `phrase_time_limit` parameters

## Environment Requirements

Required environment variable in `.env`:
- `OPENAI_API_KEY` - Get from https://platform.openai.com/api-keys

Python version: 3.8 or higher

Hardware requirements:
- Functional microphone
- Audio output device
- Active internet connection
