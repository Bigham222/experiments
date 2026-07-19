import cv2
import numpy as np
import time


def detect_hand_by_color(frame):
    """
    Simple hand detection using skin color detection with dual color space
    """
    # Convert to HSV and YCrCb color spaces for better skin detection
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    ycrcb = cv2.cvtColor(frame, cv2.COLOR_BGR2YCrCb)
    
    # Define skin color range in HSV (more restrictive)
    lower_hsv = np.array([0, 30, 60], dtype=np.uint8)
    upper_hsv = np.array([20, 150, 255], dtype=np.uint8)
    
    # Define skin color range in YCrCb
    lower_ycrcb = np.array([0, 133, 77], dtype=np.uint8)
    upper_ycrcb = np.array([255, 173, 127], dtype=np.uint8)
    
    # Create masks for both color spaces
    mask_hsv = cv2.inRange(hsv, lower_hsv, upper_hsv)
    mask_ycrcb = cv2.inRange(ycrcb, lower_ycrcb, upper_ycrcb)
    
    # Combine masks (both must agree)
    mask = cv2.bitwise_and(mask_hsv, mask_ycrcb)
    
    # Apply morphological operations to clean up the mask
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.erode(mask, kernel, iterations=2)
    mask = cv2.dilate(mask, kernel, iterations=2)
    mask = cv2.medianBlur(mask, 5)
    
    return mask


def find_hand_contours(mask, frame_width, frame_height):
    """
    Find hand contours in the mask with size constraints
    """
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return []
    
    # Filter contours by area (hand should be between 1% and 25% of frame)
    min_area = frame_width * frame_height * 0.01
    max_area = frame_width * frame_height * 0.25
    
    valid_contours = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if min_area < area < max_area:
            # Check aspect ratio (hand should be roughly rectangular)
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = max(w, h) / min(w, h)
            if aspect_ratio < 3:  # Not too elongated
                valid_contours.append(contour)
    
    # Sort by area and return top 2 (for both hands)
    valid_contours.sort(key=cv2.contourArea, reverse=True)
    return valid_contours[:2]


def get_hand_info(contour):
    """
    Extract hand information from contour
    """
    # Get bounding rectangle
    x, y, w, h = cv2.boundingRect(contour)
    
    # Get center of mass
    M = cv2.moments(contour)
    if M["m00"] != 0:
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
    else:
        cx, cy = x + w // 2, y + h // 2
    
    # Get convex hull and defects for finger detection
    hull = cv2.convexHull(contour)
    hull_indices = cv2.convexHull(contour, returnPoints=False)
    
    try:
        defects = cv2.convexityDefects(contour, hull_indices)
    except:
        defects = None
    
    return {
        'contour': contour,
        'hull': hull,
        'defects': defects,
        'center': (cx, cy),
        'bounding_box': (x, y, w, h)
    }


def main():
    # Initialize camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    # For FPS calculation
    prev_time = 0
    
    print("Hand tracking started (Color-based detection)")
    print("Controls:")
    print("  'q' - Quit")
    print("  'm' - Toggle mask view")
    print("\nMove your hand close to the camera.")
    print("Tip: Works best with good lighting and plain background.")
    
    show_mask = False
    
    while True:
        success, frame = cap.read()
        
        if not success:
            print("Error: Failed to capture frame")
            break
        
        # Flip frame horizontally for mirror view
        frame = cv2.flip(frame, 1)
        height, width, _ = frame.shape
        
        # Detect hand by color
        mask = detect_hand_by_color(frame)
        
        # Find hand contours
        hand_contours = find_hand_contours(mask, width, height)
        
        # Display number of hands detected
        hands_text = f"Hands detected: {len(hand_contours)}"
        cv2.putText(frame, hands_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Process each detected hand
        for idx, hand_contour in enumerate(hand_contours):
            # Get hand information
            hand_info = get_hand_info(hand_contour)
            
            # Use different colors for each hand
            color = (0, 255, 0) if idx == 0 else (255, 0, 255)
            
            # Draw contour
            cv2.drawContours(frame, [hand_info['contour']], -1, color, 2)
            
            # Draw convex hull
            cv2.drawContours(frame, [hand_info['hull']], -1, (255, 0, 0), 2)
            
            # Draw bounding box
            x, y, w, h = hand_info['bounding_box']
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)
            
            # Draw center point
            cx, cy = hand_info['center']
            cv2.circle(frame, (cx, cy), 10, color, -1)
            
            # Display hand position
            y_offset = 60 + (idx * 60)
            position_text = f"Hand {idx+1}: ({cx}, {cy})"
            cv2.putText(frame, position_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            size_text = f"Size: {w}x{h}"
            cv2.putText(frame, size_text, (10, y_offset + 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        # Calculate and display FPS
        current_time = time.time()
        fps = 1 / (current_time - prev_time) if prev_time > 0 else 0
        prev_time = current_time
        
        cv2.putText(frame, f"FPS: {int(fps)}", (width - 120, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # Show instructions
        cv2.putText(frame, "Press 'q' to quit, 'm' for mask view", (10, height - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Display the frame
        if show_mask:
            # Show mask alongside frame
            mask_colored = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            combined = np.hstack((frame, mask_colored))
            cv2.imshow("Hand Tracking (Frame | Mask)", combined)
        else:
            cv2.imshow("Hand Tracking", frame)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('m'):
            show_mask = not show_mask
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
