"""
Advanced gesture recognition configuration and utilities.
Customize gesture detection sensitivity and behavior.
"""

import cv2
import numpy as np

class GestureConfig:
    """Configuration for gesture recognition thresholds and parameters."""
    
    # Confidence thresholds for each gesture
    GESTURE_THRESHOLDS = {
        'move_forward': 0.85,
        'stop': 0.95,
        'aim': 0.85,
        'shoot': 0.90,
        'reload': 0.90,
        'weapon_left': 0.80,
        'weapon_right': 0.80
    }
    
    # Distance thresholds (normalized 0-1)
    DISTANCE_THRESHOLDS = {
        'pinch_distance': 0.05,        # Thumb to index distance for shoot
        'palm_spread': 0.1,            # Finger spread for open palm
        'fist_closure': 0.15,          # Finger to wrist distance for fist
        'pointing_distance': 0.2       # Index extension distance
    }
    
    # Smoothing and filtering
    SMOOTHING_FRAMES = 3              # Number of frames for gesture smoothing
    GESTURE_COOLDOWN = 0.1            # Seconds between gesture changes
    HAND_DETECTION_MIN_CONFIDENCE = 0.5
    HAND_TRACKING_MIN_CONFIDENCE = 0.5
    
    # MediaPipe settings
    STATIC_IMAGE_MODE = False
    MAX_NUM_HANDS = 2
    MODEL_COMPLEXITY = 1              # 0=lite, 1=full
    
    # Camera settings
    CAMERA_WIDTH = 1280
    CAMERA_HEIGHT = 720
    CAMERA_FPS = 30
    
    # Display settings
    SHOW_LANDMARKS = True
    SHOW_CONFIDENCE = True
    SHOW_FPS = True
    SHOW_HAND_BOX = True

class CameraCalibration:
    """Camera calibration utilities for better gesture recognition."""
    
    @staticmethod
    def calibrate_hand_size(frame):
        """
        Estimate hand size relative to frame size.
        Used for adaptive gesture detection.
        """
        h, w = frame.shape[:2]
        return {
            'frame_width': w,
            'frame_height': h,
            'diagonal': np.sqrt(w**2 + h**2)
        }
    
    @staticmethod
    def get_roi(landmarks, margin=0.2):
        """
        Get region of interest around hand for optimization.
        """
        x_coords = [lm.x for lm in landmarks.landmark]
        y_coords = [lm.y for lm in landmarks.landmark]
        
        x_min, x_max = min(x_coords), max(x_coords)
        y_min, y_max = min(y_coords), max(y_coords)
        
        x_range = x_max - x_min
        y_range = y_max - y_min
        
        x_min = max(0, x_min - margin * x_range)
        y_min = max(0, y_min - margin * y_range)
        x_max = min(1, x_max + margin * x_range)
        y_max = min(1, y_max + margin * y_range)
        
        return {
            'x_min': x_min,
            'x_max': x_max,
            'y_min': y_min,
            'y_max': y_max,
            'width': x_max - x_min,
            'height': y_max - y_min
        }

class GestureAnalyzer:
    """Analyze gesture performance and provide statistics."""
    
    def __init__(self):
        self.gesture_history = []
        self.confidence_history = []
        
    def add_gesture(self, gesture, confidence):
        """Add detected gesture to history."""
        self.gesture_history.append({
            'gesture': gesture,
            'confidence': confidence,
            'timestamp': cv2.getTickCount() / cv2.getTickFrequency()
        })
        self.confidence_history.append(confidence)
    
    def get_average_confidence(self, gesture=None):
        """Get average confidence for gesture or all gestures."""
        if not self.confidence_history:
            return 0
        
        if gesture:
            confidences = [h['confidence'] for h in self.gesture_history if h['gesture'] == gesture]
        else:
            confidences = self.confidence_history
        
        return np.mean(confidences) if confidences else 0
    
    def get_gesture_frequency(self):
        """Get frequency of each gesture."""
        freq = {}
        for h in self.gesture_history:
            gesture = h['gesture']
            freq[gesture] = freq.get(gesture, 0) + 1
        return freq
    
    def get_stats(self):
        """Get comprehensive statistics."""
        return {
            'total_detections': len(self.gesture_history),
            'average_confidence': np.mean(self.confidence_history) if self.confidence_history else 0,
            'max_confidence': max(self.confidence_history) if self.confidence_history else 0,
            'min_confidence': min(self.confidence_history) if self.confidence_history else 0,
            'gesture_frequency': self.get_gesture_frequency()
        }

class PerformanceMonitor:
    """Monitor gesture recognition performance metrics."""
    
    def __init__(self, window_size=30):
        self.frame_times = []
        self.window_size = window_size
        self.last_time = cv2.getTickCount() / cv2.getTickFrequency()
    
    def add_frame(self):
        """Record frame timing."""
        current_time = cv2.getTickCount() / cv2.getTickFrequency()
        frame_time = current_time - self.last_time
        self.frame_times.append(frame_time)
        
        if len(self.frame_times) > self.window_size:
            self.frame_times.pop(0)
        
        self.last_time = current_time
    
    def get_fps(self):
        """Get current FPS."""
        if not self.frame_times:
            return 0
        return 1.0 / np.mean(self.frame_times)
    
    def get_frame_time_ms(self):
        """Get average frame time in milliseconds."""
        if not self.frame_times:
            return 0
        return np.mean(self.frame_times) * 1000
    
    def get_latency(self):
        """Get estimated latency."""
        return self.get_frame_time_ms() / 2  # Half round-trip

# Example usage with custom thresholds
if __name__ == "__main__":
    config = GestureConfig()
    analyzer = GestureAnalyzer()
    monitor = PerformanceMonitor()
    
    print("Gesture Recognition Configuration")
    print(f"Smoothing frames: {config.SMOOTHING_FRAMES}")
    print(f"Gesture cooldown: {config.GESTURE_COOLDOWN}s")
    print(f"Camera: {config.CAMERA_WIDTH}x{config.CAMERA_HEIGHT} @ {config.CAMERA_FPS} FPS")
