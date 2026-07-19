"""Text-to-speech module for voice output."""

import pyttsx3
from gtts import gTTS
import os
import tempfile
from typing import Optional
import platform


class TextToSpeech:
    """Handles text-to-speech conversion and audio playback."""
    
    def __init__(self, engine="pyttsx3", voice_id=None, rate=175, volume=1.0):
        """
        Initialize the text-to-speech engine.
        
        Args:
            engine: TTS engine to use ('pyttsx3' or 'gtts')
            voice_id: Specific voice ID (None for default)
            rate: Speech rate (words per minute)
            volume: Audio volume (0.0 to 1.0)
        """
        self.engine_type = engine
        self.rate = rate
        self.volume = volume
        
        if engine == "pyttsx3":
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)
            
            # Set voice if specified
            if voice_id:
                self.engine.setProperty('voice', voice_id)
            else:
                # Try to find a good default voice
                self._set_default_voice()
        elif engine == "gtts":
            self.engine = None  # gTTS doesn't need persistent engine
        else:
            raise ValueError(f"Unknown engine: {engine}")
    
    def _set_default_voice(self):
        """Set a good default voice based on platform."""
        try:
            voices = self.engine.getProperty('voices')
            
            # Prefer male voices for Jarvis-like feel
            for voice in voices:
                voice_name = voice.name.lower()
                if 'david' in voice_name or 'daniel' in voice_name or 'male' in voice_name:
                    self.engine.setProperty('voice', voice.id)
                    print(f"🎙️ Using voice: {voice.name}")
                    return
            
            # If no male voice found, use first available
            if voices:
                self.engine.setProperty('voice', voices[0].id)
                print(f"🎙️ Using voice: {voices[0].name}")
        except Exception as e:
            print(f"⚠️ Could not set default voice: {e}")
    
    def speak(self, text: str, blocking=True):
        """
        Convert text to speech and play it.
        
        Args:
            text: Text to speak
            blocking: If True, wait for speech to complete
        """
        if not text or text.strip() == "":
            return
        
        try:
            if self.engine_type == "pyttsx3":
                self._speak_pyttsx3(text, blocking)
            elif self.engine_type == "gtts":
                self._speak_gtts(text)
        except Exception as e:
            print(f"❌ Error speaking: {e}")
    
    def _speak_pyttsx3(self, text: str, blocking: bool):
        """Speak using pyttsx3 engine."""
        print(f"🗣️ Jarvis: {text}")
        self.engine.say(text)
        
        if blocking:
            self.engine.runAndWait()
        else:
            # Non-blocking mode
            import threading
            thread = threading.Thread(target=self.engine.runAndWait)
            thread.start()
    
    def _speak_gtts(self, text: str):
        """Speak using Google TTS."""
        print(f"🗣️ Jarvis: {text}")
        
        # Create temporary audio file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            temp_file = fp.name
        
        try:
            # Generate speech
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(temp_file)
            
            # Play audio file
            if platform.system() == 'Windows':
                os.system(f'start /min wmplayer "{temp_file}"')
            elif platform.system() == 'Darwin':  # macOS
                os.system(f'afplay "{temp_file}"')
            else:  # Linux
                os.system(f'mpg123 "{temp_file}"')
            
        finally:
            # Clean up after a delay
            import time
            import threading
            
            def cleanup():
                time.sleep(5)
                try:
                    os.unlink(temp_file)
                except:
                    pass
            
            threading.Thread(target=cleanup, daemon=True).start()
    
    def list_voices(self):
        """List all available voices."""
        if self.engine_type != "pyttsx3":
            print("Voice listing only available for pyttsx3 engine")
            return
        
        print("\n🎙️ Available voices:")
        voices = self.engine.getProperty('voices')
        for i, voice in enumerate(voices):
            print(f"  [{i}] {voice.name}")
            print(f"      ID: {voice.id}")
            print(f"      Languages: {voice.languages}")
            print()
    
    def set_voice(self, voice_id: str):
        """
        Change the voice.
        
        Args:
            voice_id: Voice ID to use
        """
        if self.engine_type != "pyttsx3":
            print("Voice changing only available for pyttsx3 engine")
            return
        
        try:
            self.engine.setProperty('voice', voice_id)
            print(f"✅ Voice changed to: {voice_id}")
        except Exception as e:
            print(f"❌ Error changing voice: {e}")
    
    def set_rate(self, rate: int):
        """
        Change the speech rate.
        
        Args:
            rate: Speech rate in words per minute
        """
        if self.engine_type != "pyttsx3":
            return
        
        self.rate = rate
        self.engine.setProperty('rate', rate)
        print(f"✅ Speech rate set to: {rate} WPM")
    
    def set_volume(self, volume: float):
        """
        Change the volume.
        
        Args:
            volume: Volume level (0.0 to 1.0)
        """
        if self.engine_type != "pyttsx3":
            return
        
        self.volume = max(0.0, min(1.0, volume))
        self.engine.setProperty('volume', self.volume)
        print(f"✅ Volume set to: {self.volume}")


if __name__ == "__main__":
    # Test text-to-speech
    print("Testing Text-to-Speech...\n")
    
    tts = TextToSpeech(engine="pyttsx3")
    
    # List available voices
    tts.list_voices()
    
    # Test speech
    test_phrases = [
        "Hello, I am Jarvis, your personal AI assistant.",
        "How may I assist you today?",
        "Voice synthesis is functioning perfectly."
    ]
    
    for phrase in test_phrases:
        tts.speak(phrase)
        import time
        time.sleep(1)
    
    print("\n✅ Text-to-speech test complete!")
