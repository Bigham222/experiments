"""Jarvis AI Assistant - Source Package"""

__version__ = "0.1.0"
__author__ = "Your Name"
__description__ = "A voice-activated AI assistant inspired by JARVIS"

from .audio_input import AudioInputHandler
from .speech_to_text import SpeechToText
from .ai_model import AIModel
from .text_to_speech import TextToSpeech

__all__ = [
    'AudioInputHandler',
    'SpeechToText',
    'AIModel',
    'TextToSpeech',
]
