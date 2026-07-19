"""
Check what the AI actually sees - saves images to files.
This helps debug if the AI is capturing the game correctly.
"""

import sys
import os
import cv2
import numpy as np
import time

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from utils.screen_capture import ScreenCapture


def check_ai_vision():
    """Capture and save what the AI sees."""
    print("=" * 60)
    print("AI Vision Diagnostic")
    print("=" * 60)
    print("\nThis will save what the AI sees to image files.")
    print("Make sure the game is in FULLSCREEN (F11) and visible!")
    print("\nStarting in 3 seconds...")
    time.sleep(3)
    
    # Same coordinates as training
    game_region = None  # Full screen
    
    # Create screen capture
    capture = ScreenCapture(game_region, (168, 168))
    
    print("\nCapturing 10 frames...")
    
    for i in range(10):
        # Capture what AI sees (now in RGB color!)
        frame = capture.capture_frame(grayscale=False)
        
        # Convert to viewable format
        frame_display = (frame * 255).astype(np.uint8)
        
        # Convert RGB to BGR for OpenCV
        frame_display = cv2.cvtColor(frame_display, cv2.COLOR_RGB2BGR)
        
        # Scale up for viewing (2x larger)
        frame_large = cv2.resize(frame_display, (336, 336), interpolation=cv2.INTER_NEAREST)
        
        # Save to file
        filename = f'ai_vision_frame_{i+1}.png'
        cv2.imwrite(filename, frame_large)
        
        print(f"  Saved: {filename}")
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print("Diagnostic Complete!")
    print("=" * 60)
    print("\nCheck the saved images:")
    print("  - ai_vision_frame_1.png through ai_vision_frame_10.png")
    print("\nWhat you should see:")
    print("  ✓ Game visible (obstacles, ball, walls)")
    print("  ✓ Grayscale image")
    print("  ✓ Low resolution but recognizable")
    print("\nWhat indicates a problem:")
    print("  ✗ All black or all white")
    print("  ✗ Just menus or text")
    print("  ✗ Wrong part of screen")
    print("  ✗ Can't recognize game at all")
    print("\nIf there's a problem:")
    print("  1. Make sure game is FULLSCREEN (F11)")
    print("  2. Make sure game is actively playing")
    print("  3. Coordinates might be wrong")
    print("=" * 60)


if __name__ == "__main__":
    try:
        check_ai_vision()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        print("\nTip: Make sure the game window is visible")
