# Getting Started with Jarvis AI Assistant

Welcome to your Jarvis AI Assistant! This guide will help you set up and run your voice-activated AI assistant.

## Prerequisites

- Python 3.8 or higher
- A microphone for voice input
- Speakers or headphones for audio output
- An OpenAI API key (or Anthropic API key)

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

You have two options:

**Option A: Environment Variable (Recommended)**
```bash
# Windows PowerShell
$env:OPENAI_API_KEY="your-api-key-here"

# Windows CMD
set OPENAI_API_KEY=your-api-key-here

# Linux/Mac
export OPENAI_API_KEY=your-api-key-here
```

**Option B: Configuration File**
1. Copy `config/config.example.json` to `config/config.json`
2. Edit `config/config.json` and add your API key
3. **Important**: Never commit `config.json` to version control!

### 3. Test Your Setup

Run individual module tests to verify everything works:

```bash
# Test audio input
python src/audio_input.py

# Test speech recognition
python src/speech_to_text.py

# Test text-to-speech
python src/text_to_speech.py

# Test AI model (requires API key)
python src/ai_model.py
```

## Running Jarvis

### Text Mode (Recommended for First Time)

Text mode is easier to test without needing perfect microphone setup:

```bash
python main.py --mode text
```

Type your messages and Jarvis will respond with both text and voice.

### Voice Mode

Full voice-activated experience:

```bash
python main.py --mode voice
```

Say one of the wake words:
- "Hey Jarvis"
- "Jarvis"
- "Hey Assistant"

Then speak your command or question.

## Configuration Options

### AI Provider

You can use OpenAI or Anthropic:

```json
{
  "ai": {
    "provider": "openai",
    "model": "gpt-4o-mini"
  }
}
```

Or for Anthropic:

```json
{
  "ai": {
    "provider": "anthropic",
    "model": "claude-3-5-sonnet-20241022",
    "api_key": "YOUR_ANTHROPIC_API_KEY"
  }
}
```

### Speech Recognition

Default uses Google's free speech recognition:

```json
{
  "speech": {
    "recognition_engine": "google",
    "language": "en-US"
  }
}
```

For offline recognition, you can use Sphinx (less accurate):

```json
{
  "speech": {
    "recognition_engine": "sphinx",
    "language": "en-US"
  }
}
```

### Voice Settings

Customize Jarvis's voice:

```json
{
  "tts": {
    "engine": "pyttsx3",
    "rate": 175,
    "volume": 1.0,
    "voice_id": null
  }
}
```

To see available voices:
```bash
python src/text_to_speech.py
```

### Wake Words

Customize the wake words:

```json
{
  "wake_words": [
    "hey jarvis",
    "computer",
    "ok assistant"
  ]
}
```

## Troubleshooting

### Microphone Not Working

1. Check your system's default microphone settings
2. List available devices:
   ```bash
   python src/audio_input.py
   ```

### Speech Recognition Fails

1. Ensure you have internet connection (for Google Speech Recognition)
2. Speak clearly and not too fast
3. Check microphone volume levels
4. Try adjusting `energy_threshold` in `speech_to_text.py`

### No Voice Output

1. Check system volume settings
2. Verify speakers/headphones are connected
3. Try listing available voices:
   ```bash
   python src/text_to_speech.py
   ```

### API Errors

1. Verify your API key is correct
2. Check you have API credits/quota remaining
3. Ensure you have internet connection

## Usage Tips

- **Clear speech**: Speak clearly and at a normal pace
- **Quiet environment**: Reduce background noise for better recognition
- **Natural language**: Speak naturally, Jarvis understands conversational language
- **Commands**: Try commands like:
  - "Tell me a joke"
  - "What's the weather like?"
  - "Help me solve a problem"
  - "Tell me about yourself"
  
## Exiting Jarvis

- In text mode: type `quit`, `exit`, or `goodbye`
- In voice mode: say "goodbye", "exit", or press `Ctrl+C`
- Force quit: `Ctrl+C`

## Next Steps

- Check out `docs/CUSTOMIZATION.md` for advanced customization
- Review the code in `src/` to understand how it works
- Extend Jarvis with new features!

## Getting Help

If you run into issues:

1. Check the error messages carefully
2. Review the configuration file
3. Test individual components
4. Ensure all dependencies are installed
5. Check Python version (3.8+)

Enjoy your Jarvis AI Assistant! 🤖
