import cv2
import mediapipe as mp
import time
import numpy as np


class HandTracker:
    def __init__(self, max_hands=2, detection_confidence=0.7, tracking_confidence=0.5):
        """
        Initialize hand tracker with MediaPipe
        
        Args:
            max_hands: Maximum number of hands to detect
            detection_confidence: Minimum confidence for hand detection
            tracking_confidence: Minimum confidence for hand tracking
        """
        # Create hand landmarker options
        base_options = mp.tasks.BaseOptions(model_asset_path='hand_landmarker.task')
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
            running_mode=mp.tasks.vision.RunningMode.VIDEO
        )
        self.landmarker = mp.tasks.vision.HandLandmarker.create_from_options(options)
        self.mp_draw = mp.tasks.vision.drawing_utils
        self.mp_drawing_styles = mp.tasks.vision.drawing_styles
        self.mp_hands_connections = mp.tasks.vision.HandLandmarksConnections
        self.frame_count = 0
        
    def find_hands(self, frame, draw=True):
        """
        Find hands in the frame
        
        Args:
            frame: Input image frame
            draw: Whether to draw hand landmarks on the frame
            
        Returns:
            Processed frame and results
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        # Draw hand landmarks if requested
        if draw and results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
        
        return frame, results
    
    def get_hand_position(self, results, frame_width, frame_height, hand_index=0):
        """
        Get the position of a specific hand
        
        Args:
            results: MediaPipe results object
            frame_width: Width of the frame
            frame_height: Height of the frame
            hand_index: Index of the hand (0 for first hand, 1 for second)
            
        Returns:
            Dictionary with hand position data or None
        """
        if not results.multi_hand_landmarks:
            return None
        
        if hand_index >= len(results.multi_hand_landmarks):
            return None
        
        hand_landmarks = results.multi_hand_landmarks[hand_index]
        
        # Get wrist position (landmark 0)
        wrist = hand_landmarks.landmark[0]
        wrist_x = int(wrist.x * frame_width)
        wrist_y = int(wrist.y * frame_height)
        
        # Get palm center (approximate as average of landmarks 0, 5, 9, 13, 17)
        palm_landmarks = [0, 5, 9, 13, 17]
        palm_x = sum([hand_landmarks.landmark[i].x for i in palm_landmarks]) / len(palm_landmarks)
        palm_y = sum([hand_landmarks.landmark[i].y for i in palm_landmarks]) / len(palm_landmarks)
        palm_x = int(palm_x * frame_width)
        palm_y = int(palm_y * frame_height)
        
        # Get index finger tip (landmark 8)
        index_tip = hand_landmarks.landmark[8]
        index_x = int(index_tip.x * frame_width)
        index_y = int(index_tip.y * frame_height)
        
        # Get handedness (left or right)
        handedness = results.multi_handedness[hand_index].classification[0].label
        
        return {
            'handedness': handedness,
            'wrist': (wrist_x, wrist_y),
            'palm_center': (palm_x, palm_y),
            'index_tip': (index_x, index_y),
            'all_landmarks': [(int(lm.x * frame_width), int(lm.y * frame_height)) 
                            for lm in hand_landmarks.landmark]
        }


def main():
    # Initialize camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    # Initialize hand tracker
    tracker = HandTracker(max_hands=2, detection_confidence=0.7, tracking_confidence=0.5)
    
    # For FPS calculation
    prev_time = 0
    
    print("Hand tracking started. Press 'q' to quit.")
    
    while True:
        success, frame = cap.read()
        
        if not success:
            print("Error: Failed to capture frame")
            break
        
        # Flip frame horizontally for mirror view
        frame = cv2.flip(frame, 1)
        
        # Get frame dimensions
        height, width, _ = frame.shape
        
        # Find hands
        frame, results = tracker.find_hands(frame, draw=True)
        
        # Get and display hand positions
        if results.multi_hand_landmarks:
            for i in range(len(results.multi_hand_landmarks)):
                hand_pos = tracker.get_hand_position(results, width, height, i)
                
                if hand_pos:
                    # Draw circle at palm center
                    cv2.circle(frame, hand_pos['palm_center'], 10, (0, 255, 0), -1)
                    
                    # Display hand information
                    text = f"{hand_pos['handedness']} Hand"
                    pos_text = f"Palm: {hand_pos['palm_center']}"
                    
                    y_offset = 30 + (i * 60)
                    cv2.putText(frame, text, (10, y_offset), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
                    cv2.putText(frame, pos_text, (10, y_offset + 25), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        # Calculate and display FPS
        current_time = time.time()
        fps = 1 / (current_time - prev_time) if prev_time > 0 else 0
        prev_time = current_time
        
        cv2.putText(frame, f"FPS: {int(fps)}", (width - 120, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Display the frame
        cv2.imshow("Hand Tracking", frame)
        
        # Break loop on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
