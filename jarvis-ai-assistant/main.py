"""Main entry point for the Jarvis AI Assistant."""

import os
import sys
import time
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.audio_input import AudioInputHandler
from src.speech_to_text import SpeechToText
from src.ai_model import AIModel
from src.text_to_speech import TextToSpeech
from src.utils import (
    print_banner, print_info, print_success, print_error, 
    print_warning, print_jarvis, print_user, load_config, 
    save_config, get_default_config
)


class JarvisAssistant:
    """Main Jarvis AI Assistant class."""
    
    def __init__(self, config_path="config/config.json"):
        """
        Initialize Jarvis assistant.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.config = self._load_or_create_config()
        
        # Initialize components
        self.stt = None
        self.ai = None
        self.tts = None
        self.audio_input = None
        
        self.is_running = False
        self.wake_words = self.config.get("wake_words", ["hey jarvis", "jarvis"])
    
    def _load_or_create_config(self):
        """Load configuration or create default."""
        config = load_config(self.config_path)
        
        if not config:
            print_warning("Using default configuration")
            config = get_default_config()
            
            # Create config directory if it doesn't exist
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            
            # Save default config as example
            example_path = self.config_path.replace(".json", ".example.json")
            save_config(config, example_path)
            print_info(f"Example config saved to {example_path}")
        
        return config
    
    def initialize(self):
        """Initialize all components."""
        print_info("Initializing Jarvis components...")
        
        try:
            # Initialize Speech-to-Text
            stt_config = self.config.get("speech", {})
            self.stt = SpeechToText(
                engine=stt_config.get("recognition_engine", "google"),
                language=stt_config.get("language", "en-US")
            )
            print_success("Speech recognition initialized")
            
            # Initialize AI Model
            ai_config = self.config.get("ai", {})
            api_key = ai_config.get("api_key") or os.getenv("OPENAI_API_KEY")
            
            if not api_key:
                print_warning("No API key found. Please set OPENAI_API_KEY environment variable or add it to config.json")
            
            self.ai = AIModel(
                provider=ai_config.get("provider", "openai"),
                model=ai_config.get("model"),
                api_key=api_key
            )
            print_success("AI model initialized")
            
            # Initialize Text-to-Speech
            tts_config = self.config.get("tts", {})
            self.tts = TextToSpeech(
                engine=tts_config.get("engine", "pyttsx3"),
                voice_id=tts_config.get("voice_id"),
                rate=tts_config.get("rate", 175),
                volume=tts_config.get("volume", 1.0)
            )
            print_success("Text-to-speech initialized")
            
            # Initialize Audio Input (optional, for advanced features)
            audio_config = self.config.get("audio", {})
            self.audio_input = AudioInputHandler(
                sample_rate=audio_config.get("sample_rate", 16000),
                channels=audio_config.get("channels", 1)
            )
            
            print_success("All components initialized successfully!")
            return True
            
        except Exception as e:
            print_error(f"Initialization failed: {e}")
            return False
    
    def listen_for_wake_word(self):
        """Listen for wake word activation."""
        print_info(f"Listening for wake words: {', '.join(self.wake_words)}")
        
        while self.is_running:
            try:
                text = self.stt.listen_from_microphone(timeout=5)
                
                if text and self.stt.detect_wake_word(text, self.wake_words):
                    self.tts.speak("Yes, how may I help you?")
                    self.handle_conversation()
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print_error(f"Error in wake word detection: {e}")
                time.sleep(1)
    
    def handle_conversation(self):
        """Handle a single conversation exchange."""
        try:
            # Listen for user query
            print_info("Listening for your query...")
            user_input = self.stt.listen_from_microphone(timeout=10, phrase_time_limit=15)
            
            if not user_input:
                self.tts.speak("I didn't catch that. Please try again.")
                return
            
            print_user(user_input)
            
            # Check for exit commands
            if any(word in user_input.lower() for word in ["goodbye", "exit", "quit", "stop"]):
                self.tts.speak("Goodbye! It was a pleasure assisting you.")
                self.is_running = False
                return
            
            # Generate AI response
            print_info("Processing your request...")
            response = self.ai.generate_response(user_input)
            
            # Speak response
            self.tts.speak(response)
            
        except Exception as e:
            print_error(f"Error in conversation: {e}")
            self.tts.speak("I apologize, I encountered an error.")
    
    def run_interactive(self):
        """Run in interactive text mode (without voice activation)."""
        print_info("Interactive mode - Type your messages (or 'quit' to exit)")
        
        self.tts.speak("Interactive mode activated. How may I assist you?")
        
        while self.is_running:
            try:
                user_input = input(f"\n👤 You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["quit", "exit", "goodbye"]:
                    self.tts.speak("Goodbye!")
                    break
                
                # Generate and speak response
                response = self.ai.generate_response(user_input)
                print_jarvis(response)
                self.tts.speak(response)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print_error(f"Error: {e}")
    
    def start(self, mode="voice"):
        """
        Start the Jarvis assistant.
        
        Args:
            mode: Operation mode ('voice' or 'text')
        """
        print_banner()
        
        if not self.initialize():
            print_error("Failed to initialize. Please check your configuration.")
            return
        
        self.is_running = True
        
        print_success("Jarvis is ready!")
        self.tts.speak("Jarvis initialized and ready for your command.")
        
        try:
            if mode == "voice":
                self.listen_for_wake_word()
            elif mode == "text":
                self.run_interactive()
            else:
                print_error(f"Unknown mode: {mode}")
                
        except KeyboardInterrupt:
            print_info("\nShutting down...")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Clean shutdown of all components."""
        self.is_running = False
        
        if self.audio_input:
            self.audio_input.stop_recording()
        
        print_success("Jarvis has been shut down. Goodbye!")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Jarvis AI Assistant")
    parser.add_argument(
        "--mode",
        choices=["voice", "text"],
        default="text",
        help="Operation mode (voice or text)"
    )
    parser.add_argument(
        "--config",
        default="config/config.json",
        help="Path to configuration file"
    )
    
    args = parser.parse_args()
    
    # Create and start Jarvis
    jarvis = JarvisAssistant(config_path=args.config)
    jarvis.start(mode=args.mode)


if __name__ == "__main__":
    main()
