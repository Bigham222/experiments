# JARVIS Voice Assistant

A voice-activated AI assistant inspired by JARVIS from Iron Man, featuring Paul Bettany's sophisticated British accent and personality. This project integrates speech recognition, OpenAI's ChatGPT, and text-to-speech to create an interactive AI companion.

## Features

- 🎤 **Voice Recognition**: Speak naturally and JARVIS will listen and understand
- 🤖 **ChatGPT Integration**: Powered by OpenAI's GPT-4 with a custom JARVIS personality
- 🗣️ **Text-to-Speech**: Responses are spoken back with a British-accented voice
- 💬 **Conversational Memory**: Maintains context throughout your conversation
- 🎭 **Authentic Personality**: Responds like the sophisticated AI butler from Iron Man

## Prerequisites

- Python 3.8 or higher
- Microphone for voice input
- Speakers or headphones for audio output
- OpenAI API key (get one at [platform.openai.com](https://platform.openai.com))

## Installation

1. **Clone or navigate to the repository**:
   ```bash
   cd jarvis-voice-assistant
   ```

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenAI API key**:
   
   Create a `.env` file in the project root:
   ```bash
   # Copy the example file
   cp .env.example .env
   ```
   
   Then edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

## Usage

Run JARVIS with:

```bash
python jarvis.py
```

### First Run

On first run, JARVIS will:
1. Calibrate your microphone for ambient noise
2. Initialize all systems
3. Greet you and wait for your input

### Interacting with JARVIS

1. Wait for "Listening..." to appear
2. Speak your question or command
3. Wait for JARVIS to process and respond
4. The conversation continues until you say "exit", "quit", "goodbye", or "shut down"

### Example Conversations

```
You: What's the weather like today?
JARVIS: I'm afraid I don't have access to real-time weather data, sir. May I suggest checking your local weather service?

You: Tell me a joke
JARVIS: Very well, sir. Why don't scientists trust atoms? Because they make up everything. I trust you found that amusing.

You: What can you help me with?
JARVIS: Certainly, sir. I can assist with information, answer questions, help with problem-solving, provide recommendations, or simply engage in conversation. How may I be of service?
```

## Configuration

### Voice Settings

You can customize the voice by editing `src/text_to_speech.py`:

- **Speech Rate**: Adjust the `rate` parameter (default: 170 WPM)
- **Volume**: Modify the `volume` parameter (0.0 to 1.0, default: 0.9)
- **Voice Selection**: The system automatically selects a British-accented voice if available

### ChatGPT Settings

Customize the AI behavior in `src/chatgpt_interface.py`:

- **Model**: Change from `gpt-4` to `gpt-3.5-turbo` for faster/cheaper responses
- **Temperature**: Adjust creativity (0.0-1.0, default: 0.8)
- **Max Tokens**: Control response length (default: 150)

## Troubleshooting

### Microphone Issues

If JARVIS can't hear you:
- Check microphone permissions in your OS
- Ensure your microphone is set as the default input device
- Try increasing the microphone volume

### PyAudio Installation (Windows)

If you encounter issues installing PyAudio on Windows:
```bash
pip install pipwin
pipwin install pyaudio
```

### API Key Errors

If you see "OPENAI_API_KEY not found":
- Verify your `.env` file exists in the project root
- Check that the API key is correctly formatted
- Ensure there are no extra spaces or quotes around the key

### Speech Recognition Issues

If speech recognition fails frequently:
- Speak clearly and at a moderate pace
- Reduce background noise
- Adjust the `phrase_time_limit` in `src/voice_recognition.py`

## Project Structure

```
jarvis-voice-assistant/
├── jarvis.py                 # Main entry point
├── requirements.txt          # Python dependencies
├── .env.example             # Example environment variables
├── .gitignore               # Git ignore rules
├── README.md                # This file
└── src/
    ├── __init__.py          # Package initialization
    ├── config.py            # Configuration management
    ├── voice_recognition.py # Speech-to-text module
    ├── chatgpt_interface.py # OpenAI API integration
    └── text_to_speech.py    # Text-to-speech module
```

## Dependencies

- `openai` - ChatGPT API client
- `SpeechRecognition` - Voice input processing
- `pyaudio` - Audio I/O
- `pyttsx3` - Text-to-speech conversion
- `python-dotenv` - Environment variable management
- `colorama` - Terminal colors (optional)

## Notes

- **Cost**: This uses OpenAI's API which incurs costs. GPT-4 is more expensive than GPT-3.5-turbo
- **Privacy**: Voice data is sent to Google's speech recognition API and text to OpenAI
- **Internet Required**: Requires active internet connection for speech recognition and ChatGPT
- **Voice Quality**: The British accent quality depends on available system voices

## Future Enhancements

Potential improvements:
- Add wake word detection ("Hey JARVIS")
- Integrate with smart home devices
- Add custom voice training for more authentic Paul Bettany voice
- Implement local speech recognition for privacy
- Add visual interface with animations
- Multi-language support

## License

This project is for educational and personal use. JARVIS is a trademark of Marvel/Disney.

## Credits

Inspired by JARVIS from Marvel's Iron Man franchise, voiced by Paul Bettany.

---

**"I am JARVIS. You are not the mechanic, sir."**
