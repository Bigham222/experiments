"""
Voice Recognition Module
Handles speech-to-text conversion using the microphone
"""

import speech_recognition as sr


class VoiceRecognition:
    def __init__(self):
        """Initialize the speech recognizer and microphone"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise on initialization
        print("Calibrating microphone for ambient noise...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Microphone calibrated.")
    
    def listen(self):
        """
        Listen for audio input and convert to text
        
        Returns:
            str: The transcribed text from speech, or None if recognition failed
        """
        try:
            print("\nListening...")
            
            with self.microphone as source:
                # Listen for audio input
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            print("Processing speech...")
            
            # Use Google's speech recognition
            text = self.recognizer.recognize_google(audio)
            return text
            
        except sr.WaitTimeoutError:
            print("No speech detected. Please try again.")
            return None
        except sr.UnknownValueError:
            print("Sorry, I could not understand that. Please try again.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from speech recognition service; {e}")
            return None
        except Exception as e:
            print(f"Error in voice recognition: {e}")
            return None
