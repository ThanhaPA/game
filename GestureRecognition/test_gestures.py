import cv2
import numpy as np
from gesture_recognizer import GestureRecognizer, GestureType

"""
Test script for gesture recognition.
Run this to verify your hand gestures are being detected correctly.
"""

def test_gestures():
    recognizer = GestureRecognizer(min_confidence=0.7)
    cap = cv2.VideoCapture(0)
    
    print("Gesture Recognition Test")
    print("=" * 50)
    print("Testing hand gestures...")
    print("Press 'q' to quit")
    print("=" * 50)
    
    gesture_counts = {}
    start_time = cv2.getTickCount()
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)
        gesture_data = recognizer.recognize_gesture(frame)
        
        # Draw landmarks
        frame = recognizer.draw_landmarks(frame, gesture_data)
        
        # Track gesture statistics
        gesture = gesture_data.gesture_type.value
        gesture_counts[gesture] = gesture_counts.get(gesture, 0) + 1
        
        # Draw stats
        h, w, c = frame.shape
        cv2.putText(frame, f"Total Frames: {frame_count}", (10, h-50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Draw gesture history
        y_offset = 150
        for gesture_name, count in gesture_counts.items():
            text = f"{gesture_name}: {count}"
            cv2.putText(frame, text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)
            y_offset += 30
        
        cv2.imshow('Gesture Test', frame)
        frame_count += 1
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Print summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Total frames processed: {frame_count}")
    print("\nGesture detections:")
    for gesture, count in sorted(gesture_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / frame_count) * 100
        print(f"  {gesture:20} : {count:5} ({percentage:5.1f}%)")
    print("=" * 50)

if __name__ == "__main__":
    test_gestures()
