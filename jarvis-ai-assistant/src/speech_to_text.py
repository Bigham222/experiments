"""Speech recognition module for converting audio to text."""

import speech_recognition as sr
import io
import wave
import numpy as np
from typing import Optional


class SpeechToText:
    """Handles speech recognition and audio-to-text conversion."""
    
    def __init__(self, engine="google", language="en-US"):
        """
        Initialize the speech-to-text engine.
        
        Args:
            engine: Recognition engine to use ('google', 'whisper', 'sphinx')
            language: Language code for recognition
        """
        self.recognizer = sr.Recognizer()
        self.engine = engine
        self.language = language
        
        # Adjust recognition settings
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
    
    def listen_from_microphone(self, timeout=5, phrase_time_limit=None) -> Optional[str]:
        """
        Listen to microphone and convert speech to text.
        
        Args:
            timeout: Maximum time to wait for speech to start
            phrase_time_limit: Maximum time for a single phrase
            
        Returns:
            Recognized text or None if recognition failed
        """
        with sr.Microphone() as source:
            print("🎤 Listening...")
            try:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for audio
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                
                # Convert to text
                text = self.recognize_audio(audio)
                return text
                
            except sr.WaitTimeoutError:
                print("⏱️ No speech detected")
                return None
            except Exception as e:
                print(f"❌ Error listening: {e}")
                return None
    
    def recognize_audio(self, audio_data) -> Optional[str]:
        """
        Convert audio data to text using the configured engine.
        
        Args:
            audio_data: AudioData object from speech_recognition
            
        Returns:
            Recognized text or None if recognition failed
        """
        try:
            if self.engine == "google":
                text = self.recognizer.recognize_google(audio_data, language=self.language)
            elif self.engine == "sphinx":
                text = self.recognizer.recognize_sphinx(audio_data)
            elif self.engine == "whisper":
                text = self.recognizer.recognize_whisper(audio_data, language=self.language)
            else:
                raise ValueError(f"Unknown engine: {self.engine}")
            
            print(f"📝 Recognized: {text}")
            return text
            
        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Recognition service error: {e}")
            return None
        except Exception as e:
            print(f"❌ Recognition error: {e}")
            return None
    
    def audio_from_numpy(self, audio_array: np.ndarray, sample_rate: int) -> sr.AudioData:
        """
        Convert numpy array to AudioData format.
        
        Args:
            audio_array: Numpy array containing audio samples
            sample_rate: Sample rate of the audio
            
        Returns:
            AudioData object
        """
        # Convert to 16-bit PCM
        audio_int16 = (audio_array * 32767).astype(np.int16)
        
        # Create a WAV file in memory
        wav_io = io.BytesIO()
        with wave.open(wav_io, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_int16.tobytes())
        
        # Get WAV data
        wav_data = wav_io.getvalue()
        
        # Create AudioData object
        audio_data = sr.AudioData(wav_data, sample_rate, 2)
        return audio_data
    
    def detect_wake_word(self, text: str, wake_words: list) -> bool:
        """
        Check if the recognized text contains a wake word.
        
        Args:
            text: Recognized text to check
            wake_words: List of wake words to detect
            
        Returns:
            True if wake word detected, False otherwise
        """
        if not text:
            return False
        
        text_lower = text.lower()
        for wake_word in wake_words:
            if wake_word.lower() in text_lower:
                print(f"✅ Wake word detected: {wake_word}")
                return True
        return False


if __name__ == "__main__":
    # Test speech recognition
    stt = SpeechToText(engine="google")
    
    print("Say something...")
    text = stt.listen_from_microphone(timeout=5)
    
    if text:
        print(f"\n✅ You said: {text}")
        
        # Test wake word detection
        wake_words = ["hey jarvis", "jarvis", "hey assistant"]
        if stt.detect_wake_word(text, wake_words):
            print("🎯 Wake word detected!")
    else:
        print("\n❌ No speech recognized")
