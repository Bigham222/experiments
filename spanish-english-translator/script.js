// DOM Elements
const micBtn = document.getElementById('mic-btn');
const stopBtn = document.getElementById('stop-btn');
const spanishText = document.getElementById('spanish-text');
const englishText = document.getElementById('english-text');
const statusElement = document.getElementById('status');
const latencyElement = document.getElementById('latency');

// Speech recognition setup
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let isListening = false;

// Speech synthesis
const synth = window.speechSynthesis;

// Translation state
const translationCache = new Map();
let lastTranslatedText = '';
let translationTimeout = null;
const TRANSLATION_DELAY = 800; // ms - delay after speech pauses to translate

// Update status indicator
function setStatus(status, className) {
    statusElement.textContent = status;
    statusElement.className = `status ${className}`;
}

// Initialize speech recognition
function initRecognition() {
    if (!SpeechRecognition) {
        setStatus('Speech recognition not supported', 'error');
        return null;
    }

    recognition = new SpeechRecognition();
    recognition.lang = 'es-ES'; // Spanish
    recognition.continuous = true; // Keep listening
    recognition.interimResults = true; // Show partial results

    recognition.onstart = () => {
        isListening = true;
        setStatus('Listening...', 'translating');
        micBtn.disabled = true;
        stopBtn.disabled = false;
    };

    recognition.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
                finalTranscript += transcript + ' ';
            } else {
                interimTranscript += transcript;
            }
        }

        const currentText = finalTranscript + interimTranscript;
        spanishText.textContent = currentText;

        // Clear previous timeout
        if (translationTimeout) {
            clearTimeout(translationTimeout);
        }

        // Translate after a short pause (or immediately if final)
        if (currentText.trim() && currentText.trim() !== lastTranslatedText) {
            const textToTranslate = currentText.trim();
            const delay = finalTranscript ? 0 : TRANSLATION_DELAY;
            
            translationTimeout = setTimeout(() => {
                lastTranslatedText = textToTranslate;
                translateAndSpeak(textToTranslate);
            }, delay);
        }
    };

    recognition.onerror = (event) => {
        console.error('Recognition error:', event.error);
        setStatus(`Error: ${event.error}`, 'error');
        stopListening();
    };

    recognition.onend = () => {
        if (isListening) {
            // Auto-restart if still supposed to be listening
            recognition.start();
        }
    };

    return recognition;
}

// Translate text using MyMemory API and speak result
async function translateAndSpeak(text) {
    if (!text.trim()) return;

    // Check cache first
    if (translationCache.has(text)) {
        const cached = translationCache.get(text);
        englishText.textContent = cached;
        speakEnglish(cached);
        latencyElement.textContent = 'Latency: <1ms (cached)';
        return;
    }

    const startTime = performance.now();

    try {
        // Using MyMemory Translation API - free and fast
        const encodedText = encodeURIComponent(text);
        const url = `https://api.mymemory.translated.net/get?q=${encodedText}&langpair=es|en`;
        
        const response = await fetch(url);
        const data = await response.json();

        if (data.responseStatus === 200 && data.responseData) {
            const translation = data.responseData.translatedText;
            const endTime = performance.now();
            const latency = Math.round(endTime - startTime);

            englishText.textContent = translation;
            latencyElement.textContent = `Latency: ${latency}ms`;

            // Cache the result
            translationCache.set(text, translation);

            // Limit cache size to prevent memory issues
            if (translationCache.size > 100) {
                const firstKey = translationCache.keys().next().value;
                translationCache.delete(firstKey);
            }

            // Speak the translation
            speakEnglish(translation);
        } else {
            throw new Error('Translation failed');
        }
    } catch (error) {
        console.error('Translation error:', error);
        setStatus('Translation error', 'error');
    }
}

// Text-to-speech for English output
function speakEnglish(text) {
    // Cancel any ongoing speech
    synth.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'en-US'; // English
    utterance.rate = 1.0; // Normal speed
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    // Try to find an English voice
    const voices = synth.getVoices();
    const englishVoice = voices.find(voice => voice.lang.startsWith('en'));
    if (englishVoice) {
        utterance.voice = englishVoice;
    }

    synth.speak(utterance);
}

// Start listening to microphone
function startListening() {
    if (!recognition) {
        recognition = initRecognition();
    }

    if (recognition && !isListening) {
        spanishText.textContent = 'Speak in Spanish...';
        englishText.textContent = 'Translation will appear here...';
        lastTranslatedText = '';
        try {
            recognition.start();
        } catch (error) {
            console.error('Recognition start error:', error);
        }
    }
}

// Stop listening
function stopListening() {
    isListening = false;
    if (recognition) {
        recognition.stop();
    }
    synth.cancel(); // Stop any ongoing speech
    setStatus('Stopped', 'ready');
    micBtn.disabled = false;
    stopBtn.disabled = true;
}

// Event listeners
micBtn.addEventListener('click', startListening);
stopBtn.addEventListener('click', stopListening);

// Load voices when they become available
if (synth.onvoiceschanged !== undefined) {
    synth.onvoiceschanged = () => {
        synth.getVoices(); // Preload voices
    };
}

// Initialize
setStatus('Ready - Click mic to start', 'ready');
