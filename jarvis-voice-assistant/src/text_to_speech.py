"""
Text-to-Speech Module
Converts text responses to speech with customizable voice properties
"""

import pyttsx3


class TextToSpeech:
    def __init__(self):
        """Initialize the text-to-speech engine with Jarvis-like voice settings"""
        self.engine = pyttsx3.init()
        self._configure_voice()
    
    def _configure_voice(self):
        """Configure the voice properties"""
        voices = self.engine.getProperty('voices')
        british_voice_keywords = ['david', 'george', 'daniel', 'alex', 'british', 'uk']
        selected_voice = None
        
        for voice in voices:
            voice_name_lower = voice.name.lower()
            if any(keyword in voice_name_lower for keyword in british_voice_keywords):
                selected_voice = voice.id
                print(f"Selected voice: {voice.name}")
                break
        
        if not selected_voice and len(voices) > 0:
            selected_voice = voices[0].id
            print(f"Using default voice: {voices[0].name}")
        
        if selected_voice:
            self.engine.setProperty('voice', selected_voice)
        
        self.engine.setProperty('rate', 170)
        self.engine.setProperty('volume', 0.9)
    
    def speak(self, text):
        """
        Convert text to speech and play it
        
        Args:
            text (str): The text to speak
        """
        try:
            # Stop any ongoing speech
            self.engine.stop()
            
            # Queue the new text and speak
            self.engine.say(text)
            self.engine.runAndWait()
            
            # Ensure engine is stopped after speaking
            self.engine.stop()
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
            # Try to reinitialize engine if it failed
            try:
                self.engine = pyttsx3.init()
                self._configure_voice()
            except:
                pass
