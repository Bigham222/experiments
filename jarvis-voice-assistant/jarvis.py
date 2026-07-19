#!/usr/bin/env python3
"""
JARVIS - Just A Rather Very Intelligent System
A voice-activated AI assistant inspired by Iron Man's JARVIS
"""

import sys
from src.voice_recognition import VoiceRecognition
from src.chatgpt_interface import ChatGPTInterface
from src.text_to_speech import TextToSpeech
from src.config import Config


class Jarvis:
    def __init__(self):
        """Initialize JARVIS with all necessary components"""
        print("Initializing JARVIS systems...")
        
        self.config = Config()
        self.voice_recognition = VoiceRecognition()
        self.chatgpt = ChatGPTInterface(self.config.get_openai_api_key())
        self.tts = TextToSpeech()
        
        print("JARVIS is online, sir.")
        self.tts.speak("Good day, sir. JARVIS at your service.")
    
    def listen(self):
        """Listen for user input"""
        return self.voice_recognition.listen()
    
    def think(self, user_input):
        """Process user input through ChatGPT"""
        return self.chatgpt.get_response(user_input)
    
    def speak(self, response):
        """Convert response to speech"""
        self.tts.speak(response)
    
    def run(self):
        """Main conversation loop"""
        try:
            while True:
                # Listen for user input
                user_input = self.listen()
                
                if user_input is None:
                    continue
                
                print(f"You: {user_input}")
                
                # Check for exit commands
                if user_input.lower() in ['exit', 'quit', 'goodbye', 'shut down']:
                    self.speak("Goodbye, sir. It has been a pleasure serving you.")
                    break
                
                # Get response from ChatGPT
                response = self.think(user_input)
                print(f"JARVIS: {response}")
                
                # Speak the response
                self.speak(response)
        
        except KeyboardInterrupt:
            print("\n\nShutting down JARVIS...")
            self.speak("Systems shutting down. Goodbye, sir.")
        except Exception as e:
            print(f"Error: {e}")
            self.speak("I apologize, sir. I seem to be experiencing technical difficulties.")


def main():
    """Entry point for JARVIS"""
    try:
        jarvis = Jarvis()
        jarvis.run()
    except Exception as e:
        print(f"Failed to initialize JARVIS: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
