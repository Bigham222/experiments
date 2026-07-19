# Spanish to English Voice Translator

A real-time speech-to-speech translator that listens to Spanish from your microphone and speaks English translation through your headphones. Built with vanilla JavaScript using Web Speech API.

## Features

- **Speech Recognition**: Listens to Spanish speech via microphone using Web Speech API
- **Real-time Translation**: Translates spoken Spanish to English using MyMemory API
- **Text-to-Speech**: Speaks English translation through your audio output
- **Continuous Listening**: Keeps listening until you stop, translating each complete phrase
- **Smart Caching**: Caches translations to provide instant results for repeated phrases
- **Visual Feedback**: Shows what's being heard and the translation on screen
- **No API Key Required**: Uses free browser APIs and MyMemory Translation API
- **Latency Display**: Shows translation response time for transparency

## How to Use

1. Open `index.html` in any modern web browser (Chrome, Edge, or Safari recommended)
2. Click the "🎤 Start" button to begin listening
3. Grant microphone permission when prompted
4. Speak in Spanish - you'll see your words appear on screen
5. Hear the English translation spoken through your headphones/speakers
6. Click "⏹️ Stop" to stop listening

## Technical Details

### Technologies Used

- **Web Speech API (Recognition)**: Converts Spanish speech to text
- **Web Speech API (Synthesis)**: Converts English text to speech
- **MyMemory Translation API**: Translates Spanish text to English
- **Caching**: Stores up to 100 recent translations for instant retrieval
- **Continuous Recognition**: Auto-restarts listening for seamless experience

### API

Uses the [MyMemory Translation API](https://mymemory.translated.net/doc/spec.php):
- Free to use, no API key required
- Rate limit: 1000 requests per day per IP
- Supports Spanish (es) to English (en) translation

## Browser Requirements

- Chrome, Edge, or Safari (Web Speech API support required)
- Microphone access
- Audio output (headphones/speakers)
- Internet connection for translation API calls

**Note**: Firefox has limited Web Speech API support. Chrome/Edge recommended for best experience.

## Project Structure

```
spanish-english-translator/
├── index.html      # Main HTML structure
├── style.css       # Styling and layout
├── script.js       # Translation logic
└── README.md       # Documentation
```

## Local Development

Simply open `index.html` in your browser. No build process or dependencies required.

## Future Enhancements

- Add support for additional language pairs
- Offline translation using local models
- Adjustable speech rate and voice selection
- Translation history with playback
- Conversation mode (bidirectional translation)
- Dark mode

## License

MIT License - Feel free to use and modify as needed.
