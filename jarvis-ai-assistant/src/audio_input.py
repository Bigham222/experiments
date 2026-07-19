"""Audio input handler for capturing microphone audio."""

import sounddevice as sd
import numpy as np
from queue import Queue
import threading


class AudioInputHandler:
    """Handles real-time audio capture from microphone."""
    
    def __init__(self, sample_rate=16000, channels=1, chunk_duration=0.1):
        """
        Initialize the audio input handler.
        
        Args:
            sample_rate: Audio sample rate in Hz
            channels: Number of audio channels (1 for mono)
            chunk_duration: Duration of each audio chunk in seconds
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_duration = chunk_duration
        self.chunk_size = int(sample_rate * chunk_duration)
        self.audio_queue = Queue()
        self.is_recording = False
        self.stream = None
        
    def audio_callback(self, indata, frames, time_info, status):
        """Callback function for audio stream."""
        if status:
            print(f"Audio input status: {status}")
        self.audio_queue.put(indata.copy())
    
    def start_recording(self):
        """Start capturing audio from the microphone."""
        if self.is_recording:
            return
            
        self.is_recording = True
        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=self.audio_callback,
            blocksize=self.chunk_size
        )
        self.stream.start()
        print("🎤 Audio recording started...")
    
    def stop_recording(self):
        """Stop capturing audio."""
        if not self.is_recording:
            return
            
        self.is_recording = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
        print("🎤 Audio recording stopped.")
    
    def get_audio_chunk(self, timeout=None):
        """
        Get the next audio chunk from the queue.
        
        Args:
            timeout: Maximum time to wait for audio chunk
            
        Returns:
            numpy array of audio data or None if queue is empty
        """
        try:
            return self.audio_queue.get(timeout=timeout)
        except:
            return None
    
    def clear_queue(self):
        """Clear all pending audio chunks from the queue."""
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except:
                break
    
    def get_audio_level(self, audio_data):
        """
        Calculate the audio level (volume) of the given audio data.
        
        Args:
            audio_data: numpy array of audio samples
            
        Returns:
            float representing the audio level (0.0 to 1.0)
        """
        return float(np.abs(audio_data).mean())
    
    def list_devices(self):
        """List all available audio input devices."""
        print("\nAvailable audio input devices:")
        devices = sd.query_devices()
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                print(f"  [{i}] {device['name']}")
        return devices


if __name__ == "__main__":
    # Test the audio input handler
    handler = AudioInputHandler()
    handler.list_devices()
    
    print("\nTesting audio capture for 3 seconds...")
    handler.start_recording()
    
    import time
    for _ in range(30):  # 3 seconds at 0.1s chunks
        chunk = handler.get_audio_chunk(timeout=1.0)
        if chunk is not None:
            level = handler.get_audio_level(chunk)
            print(f"Audio level: {level:.4f}", end="\r")
        time.sleep(0.1)
    
    handler.stop_recording()
    print("\n✅ Audio test complete!")
