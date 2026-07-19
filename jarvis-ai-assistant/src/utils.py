"""Utility functions for the Jarvis AI Assistant."""

import os
import json
from typing import Dict, Any
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)


def print_banner():
    """Print the Jarvis startup banner."""
    banner = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════╗
║                                                       ║
║        ▄▄▄██  ▄▄▄    ██▀███  ██▒   ██   ▄█  ██████   ║
║          ▒██ ▒████▄  ▓██   ██ ▓██░   ██  ██▄ ▒██    ▒  ║
║          ░██ ▒██  ▀█▄ ▓██▄▄██ ▓██  ░██  ▓███▄░░ ▓██▄    ║
║       ▓██▄██ ░██▄▄▄▄██▓██ █▄ ▒██   ██  ▓██ █▄ ▒   ██▒ ║
║        ▓███▒ ▓█   ▓██ ▒██▒ █▄░ ████▓▒░▒██▒ █▄▒██████▒▒ ║
║        ▒▓▒▒░ ▒▒   ▓▒█░▒ ▒▒ ▓▒░ ▒░▒░▒░ ▒ ▒▒ ▓▒▒ ▒▓▒ ▒ ░ ║
║        ▒ ░▒░  ▒   ▒▒ ░░ ░▒ ▒░  ░ ▒ ▒░ ░ ░▒ ▒░░ ░▒  ░ ░ ║
║        ░ ░ ░  ░   ▒   ░ ░░ ░ ░ ░ ░ ▒  ░ ░░ ░ ░  ░  ░   ║
║        ░   ░      ░  ░░  ░       ░ ░  ░  ░         ░   ║
║                                                       ║
║          Just A Rather Very Intelligent System        ║
║                                                       ║
╚═══════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""
    print(banner)


def print_info(message: str):
    """Print an info message."""
    print(f"{Fore.BLUE}ℹ️  {message}{Style.RESET_ALL}")


def print_success(message: str):
    """Print a success message."""
    print(f"{Fore.GREEN}✅ {message}{Style.RESET_ALL}")


def print_error(message: str):
    """Print an error message."""
    print(f"{Fore.RED}❌ {message}{Style.RESET_ALL}")


def print_warning(message: str):
    """Print a warning message."""
    print(f"{Fore.YELLOW}⚠️  {message}{Style.RESET_ALL}")


def print_jarvis(message: str):
    """Print a message from Jarvis."""
    print(f"{Fore.CYAN}🤖 Jarvis: {Style.RESET_ALL}{message}")


def print_user(message: str):
    """Print a user message."""
    print(f"{Fore.GREEN}👤 You: {Style.RESET_ALL}{message}")


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from a JSON file.
    
    Args:
        config_path: Path to the configuration file
        
    Returns:
        Configuration dictionary
    """
    try:
        if not os.path.exists(config_path):
            print_warning(f"Config file not found: {config_path}")
            return {}
        
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        print_success(f"Configuration loaded from {config_path}")
        return config
        
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON in config file: {e}")
        return {}
    except Exception as e:
        print_error(f"Error loading config: {e}")
        return {}


def save_config(config: Dict[str, Any], config_path: str) -> bool:
    """
    Save configuration to a JSON file.
    
    Args:
        config: Configuration dictionary
        config_path: Path to save the configuration
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        
        print_success(f"Configuration saved to {config_path}")
        return True
        
    except Exception as e:
        print_error(f"Error saving config: {e}")
        return False


def get_default_config() -> Dict[str, Any]:
    """
    Get the default configuration.
    
    Returns:
        Default configuration dictionary
    """
    return {
        "ai": {
            "provider": "openai",
            "model": "gpt-4o-mini",
            "api_key": ""
        },
        "speech": {
            "recognition_engine": "google",
            "language": "en-US"
        },
        "tts": {
            "engine": "pyttsx3",
            "rate": 175,
            "volume": 1.0,
            "voice_id": None
        },
        "wake_words": [
            "hey jarvis",
            "jarvis",
            "hey assistant"
        ],
        "audio": {
            "sample_rate": 16000,
            "channels": 1
        }
    }


def format_time(seconds: float) -> str:
    """
    Format seconds into a readable time string.
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted time string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def validate_api_key(api_key: str) -> bool:
    """
    Validate if an API key looks valid.
    
    Args:
        api_key: API key to validate
        
    Returns:
        True if it looks valid, False otherwise
    """
    if not api_key or api_key.strip() == "":
        return False
    
    # Basic validation - check if it has reasonable length
    if len(api_key) < 20:
        return False
    
    return True


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


if __name__ == "__main__":
    # Test utility functions
    print_banner()
    print()
    
    print_info("This is an info message")
    print_success("This is a success message")
    print_warning("This is a warning message")
    print_error("This is an error message")
    print_jarvis("Hello, I am Jarvis!")
    print_user("Hello Jarvis!")
    
    print("\nDefault Configuration:")
    config = get_default_config()
    print(json.dumps(config, indent=2))
