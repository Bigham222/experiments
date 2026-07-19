# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

A speech-to-speech translator that listens to Spanish via microphone and speaks English translation through audio output. Uses browser Web Speech API (recognition + synthesis) and MyMemory Translation API. Static web app with no build process or dependencies - just HTML, CSS, and JavaScript.

## Development Commands

### Running the Application
Open `index.html` directly in a browser:
```pwsh
# Windows
Start-Process index.html

# Or use a simple HTTP server if needed
python -m http.server 8000
```

### Testing
This project has no automated tests. Manual testing is done by:
1. Opening `index.html` in Chrome, Edge, or Safari (Firefox has limited Web Speech API support)
2. Clicking the microphone button and granting permissions
3. Speaking Spanish and verifying English audio output plays
4. Checking that transcriptions appear on screen

## Architecture

### Core Components

**Speech-to-Speech Flow:**
1. Microphone → Web Speech API Recognition (Spanish, `es-ES`)
2. `recognition.onresult` fires with interim and final transcripts
3. Final transcripts → `translateAndSpeak()`
4. Check cache → If miss, call MyMemory API
5. English text → `speakEnglish()` → Web Speech API Synthesis (`en-US`)

**Key Technical Patterns:**
- **Continuous Recognition**: `recognition.continuous = true` + auto-restart in `onend` handler keeps microphone active
- **Interim Results**: `recognition.interimResults = true` shows real-time transcription as user speaks
- **Duplicate Prevention**: `lastTranslatedText` tracker prevents re-translating same phrase
- **Caching**: LRU-style cache (Map) stores up to 100 translations, evicting oldest entries
- **Speech Synthesis**: Finds English voice from available voices, cancels previous utterance before speaking new one
- **State Management**: Button enable/disable states, status indicators (ready/listening/error)

### API Integration

**MyMemory Translation API:**
- Endpoint: `https://api.mymemory.translated.net/get?q={text}&langpair=es|en`
- No API key required
- Rate limit: 1000 requests/day per IP
- Response format: `{ responseStatus: 200, responseData: { translatedText: "..." } }`

**Error Handling:**
- Network errors caught in try/catch
- Failed responses set status to 'Error' and display user-friendly message
- No retry logic implemented

### Browser API Integration

**Web Speech API - Recognition:**
- `SpeechRecognition` / `webkitSpeechRecognition` for cross-browser support
- Language set to `es-ES` (Spanish)
- Event handlers: `onstart`, `onresult`, `onerror`, `onend`
- Auto-restart mechanism in `onend` maintains continuous listening

**Web Speech API - Synthesis:**
- `window.speechSynthesis` for text-to-speech
- `SpeechSynthesisUtterance` configured for `en-US` English
- Voice selection attempts to find native English voice
- `synth.cancel()` prevents audio overlap

### File Responsibilities

- **index.html**: DOM structure with mic/stop buttons and text display divs
- **script.js**: All application logic (speech recognition/synthesis, API calls, caching)
- **style.css**: Styling with green mic button, red stop button, responsive layout

## Important Constraints

- **No Dependencies**: Keep the project dependency-free (no npm, no frameworks)
- **Browser-Only**: Application must run directly in browsers without a build step
- **Browser Compatibility**: Requires Chrome, Edge, or Safari for Web Speech API support (Firefox support is limited)
- **Microphone Required**: User must grant microphone permissions
- **API Rate Limits**: Respect the 1000 requests/day limit when testing
- **Cache Size**: Translation cache limited to 100 entries to prevent memory issues

## Coding Conventions

- Use modern ES6+ JavaScript (async/await, arrow functions, const/let)
- DOM manipulation via `getElementById` (no jQuery or frameworks)
- Clear variable names that explain purpose (`isListening`, `translationCache`, `lastTranslatedText`)
- Comments explain "why" not "what" (e.g., auto-restart logic, cache eviction)
- Handle Web Speech API browser prefixes (`SpeechRecognition || webkitSpeechRecognition`)
