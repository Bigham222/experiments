"""Tests for speech-to-text functionality."""

import unittest
from unittest.mock import Mock, patch
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.speech_to_text import SpeechToText


class TestSpeechToText(unittest.TestCase):
    """Test cases for SpeechToText class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.stt = SpeechToText(engine="google")
    
    def test_initialization(self):
        """Test that SpeechToText initializes correctly."""
        self.assertEqual(self.stt.engine, "google")
        self.assertEqual(self.stt.language, "en-US")
        self.assertIsNotNone(self.stt.recognizer)
    
    def test_wake_word_detection_positive(self):
        """Test wake word detection with valid wake word."""
        text = "Hey Jarvis, what time is it?"
        wake_words = ["hey jarvis", "jarvis"]
        
        result = self.stt.detect_wake_word(text, wake_words)
        self.assertTrue(result)
    
    def test_wake_word_detection_negative(self):
        """Test wake word detection without wake word."""
        text = "What time is it?"
        wake_words = ["hey jarvis", "jarvis"]
        
        result = self.stt.detect_wake_word(text, wake_words)
        self.assertFalse(result)
    
    def test_wake_word_detection_case_insensitive(self):
        """Test that wake word detection is case insensitive."""
        text = "HEY JARVIS, help me"
        wake_words = ["hey jarvis"]
        
        result = self.stt.detect_wake_word(text, wake_words)
        self.assertTrue(result)
    
    def test_wake_word_detection_empty_text(self):
        """Test wake word detection with empty text."""
        text = ""
        wake_words = ["hey jarvis"]
        
        result = self.stt.detect_wake_word(text, wake_words)
        self.assertFalse(result)
    
    def test_wake_word_detection_none_text(self):
        """Test wake word detection with None text."""
        text = None
        wake_words = ["hey jarvis"]
        
        result = self.stt.detect_wake_word(text, wake_words)
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
