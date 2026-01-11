import cv2
import mediapipe as mp
import numpy as np
from dataclasses import dataclass
from enum import Enum
import json
import zmq
import threading
import time
from collections import deque

class GestureType(Enum):
    IDLE = "idle"
    MOVE_FORWARD = "move_forward"
    STOP = "stop"
    AIM = "aim"
    SHOOT = "shoot"
    RELOAD = "reload"
    WEAPON_CHANGE_LEFT = "weapon_left"
    WEAPON_CHANGE_RIGHT = "weapon_right"

@dataclass
class GestureData:
    gesture_type: GestureType
    confidence: float
    hand_positions: dict
    timestamp: float

class GestureRecognizer:
    """
    Real-time hand gesture recognition using MediaPipe.
    Maps hand gestures to game actions with smooth detection and filtering.
    """
    
    def __init__(self, min_confidence=0.7, smoothing_frames=3):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.min_confidence = min_confidence
        self.smoothing_frames = smoothing_frames
        self.gesture_history = deque(maxlen=smoothing_frames)
        self.last_gesture = GestureType.IDLE
        self.last_gesture_time = time.time()
        self.gesture_cooldown = 0.1  # 100ms between gesture changes
        
    def calculate_distance(self, point1, point2):
        """Calculate Euclidean distance between two points."""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def is_palm_open(self, hand_landmarks):
        """Detect if palm is open (move forward)."""
        # Open palm: fingers extended, hand relatively flat
        thumb = hand_landmarks[4]
        index_pip = hand_landmarks[6]
        middle_pip = hand_landmarks[10]
        ring_pip = hand_landmarks[14]
        pinky_pip = hand_landmarks[18]
        palm = hand_landmarks[9]
        
        # Check if fingers are extended (above palm)
        fingers_extended = (
            index_pip.y < palm.y and
            middle_pip.y < palm.y and
            ring_pip.y < palm.y and
            pinky_pip.y < palm.y
        )
        
        # Check if fingers are spread apart
        index_to_pinky = self.calculate_distance(
            (hand_landmarks[8].x, hand_landmarks[8].y),
            (hand_landmarks[20].x, hand_landmarks[20].y)
        )
        
        return fingers_extended and index_to_pinky > 0.1
    
    def is_closed_fist(self, hand_landmarks):
        """Detect closed fist (stop)."""
        wrist = hand_landmarks[0]
        index_tip = hand_landmarks[8]
        middle_tip = hand_landmarks[12]
        ring_tip = hand_landmarks[16]
        pinky_tip = hand_landmarks[20]
        
        # All fingers should be close to wrist
        index_dist = self.calculate_distance((index_tip.x, index_tip.y), (wrist.x, wrist.y))
        middle_dist = self.calculate_distance((middle_tip.x, middle_tip.y), (wrist.x, wrist.y))
        ring_dist = self.calculate_distance((ring_tip.x, ring_tip.y), (wrist.x, wrist.y))
        pinky_dist = self.calculate_distance((pinky_tip.x, pinky_tip.y), (wrist.x, wrist.y))
        
        return (index_dist < 0.15 and middle_dist < 0.15 and 
                ring_dist < 0.15 and pinky_dist < 0.15)
    
    def is_index_pointing(self, hand_landmarks):
        """Detect index finger pointing (aim)."""
        wrist = hand_landmarks[0]
        index_tip = hand_landmarks[8]
        index_pip = hand_landmarks[6]
        middle_tip = hand_landmarks[12]
        
        # Index extended
        index_extended = index_tip.y < index_pip.y
        
        # Other fingers folded
        middle_folded = middle_tip.y > index_pip.y
        
        # Index pointing away from wrist
        index_dist = self.calculate_distance((index_tip.x, index_tip.y), (wrist.x, wrist.y))
        
        return index_extended and middle_folded and index_dist > 0.2
    
    def is_pinch(self, hand_landmarks):
        """Detect thumb and index pinch (shoot)."""
        thumb_tip = hand_landmarks[4]
        index_tip = hand_landmarks[8]
        
        pinch_distance = self.calculate_distance(
            (thumb_tip.x, thumb_tip.y),
            (index_tip.x, index_tip.y)
        )
        
        return pinch_distance < 0.05
    
    def are_two_fingers_raised(self, hand_landmarks):
        """Detect two fingers raised (reload)."""
        index_tip = hand_landmarks[8]
        middle_tip = hand_landmarks[12]
        ring_tip = hand_landmarks[16]
        pinky_tip = hand_landmarks[20]
        palm = hand_landmarks[9]
        
        # Index and middle above palm, ring and pinky below
        index_up = index_tip.y < palm.y
        middle_up = middle_tip.y < palm.y
        ring_down = ring_tip.y > palm.y
        pinky_down = pinky_tip.y > palm.y
        
        return index_up and middle_up and ring_down and pinky_down
    
    def detect_swipe(self, hand_landmarks_history):
        """Detect left/right swipe gestures."""
        if len(hand_landmarks_history) < 5:
            return None
        
        current_hand = hand_landmarks_history[-1]
        prev_hand = hand_landmarks_history[0]
        
        # Calculate wrist movement
        wrist_movement_x = current_hand[0].x - prev_hand[0].x
        wrist_movement_y = current_hand[0].y - prev_hand[0].y
        
        # Horizontal swipe with minimal vertical movement
        if abs(wrist_movement_x) > 0.15 and abs(wrist_movement_y) < 0.1:
            if wrist_movement_x < -0.15:
                return GestureType.WEAPON_CHANGE_LEFT
            elif wrist_movement_x > 0.15:
                return GestureType.WEAPON_CHANGE_RIGHT
        
        return None
    
    def recognize_gesture(self, frame):
        """
        Recognize hand gesture from frame.
        Returns GestureData with detected gesture and confidence.
        """
        h, w, c = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        gesture = GestureType.IDLE
        confidence = 0.0
        hand_positions = {}
        
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            hand_handedness = results.multi_handedness[0]
            
            # Store current landmarks for smoothing
            landmarks_list = [lm for lm in hand_landmarks.landmark]
            self.gesture_history.append(landmarks_list)
            
            # Check for specific gestures
            if self.is_closed_fist(hand_landmarks):
                gesture = GestureType.STOP
                confidence = 0.95
            elif self.is_pinch(hand_landmarks):
                gesture = GestureType.SHOOT
                confidence = 0.9
            elif self.is_index_pointing(hand_landmarks):
                gesture = GestureType.AIM
                confidence = 0.85
            elif self.are_two_fingers_raised(hand_landmarks):
                gesture = GestureType.RELOAD
                confidence = 0.9
            elif self.is_palm_open(hand_landmarks):
                gesture = GestureType.MOVE_FORWARD
                confidence = 0.85
            else:
                # Check for swipes using history
                swipe = self.detect_swipe(landmarks_list if len(self.gesture_history) == 1 else 
                                        [lm for lm in self.gesture_history])
                if swipe:
                    gesture = swipe
                    confidence = 0.8
            
            # Store hand position
            wrist = hand_landmarks.landmark[0]
            hand_positions['wrist'] = {'x': wrist.x, 'y': wrist.y, 'z': wrist.z}
            
            # Apply smoothing and confidence threshold
            if confidence >= self.min_confidence:
                current_time = time.time()
                if gesture != self.last_gesture and (current_time - self.last_gesture_time) > self.gesture_cooldown:
                    self.last_gesture = gesture
                    self.last_gesture_time = current_time
                else:
                    gesture = self.last_gesture
            else:
                gesture = GestureType.IDLE
        
        return GestureData(
            gesture_type=gesture,
            confidence=confidence,
            hand_positions=hand_positions,
            timestamp=time.time()
        )
    
    def draw_landmarks(self, frame, gesture_data):
        """Draw hand landmarks and gesture info on frame."""
        h, w, c = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )
        
        # Draw gesture info
        text = f"Gesture: {gesture_data.gesture_type.value}"
        confidence_text = f"Confidence: {gesture_data.confidence:.2f}"
        
        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                   1, (0, 255, 0), 2)
        cv2.putText(frame, confidence_text, (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 
                   0.7, (100, 200, 100), 2)
        
        return frame

class GestureServer:
    """
    Server that runs gesture recognition and sends data to game via ZMQ.
    Runs in separate thread for low-latency communication.
    """
    
    def __init__(self, port=5555):
        self.port = port
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PUB)
        self.socket.bind(f"tcp://127.0.0.1:{port}")
        self.recognizer = GestureRecognizer()
        self.running = True
        self.fps_counter = 0
        self.fps_time = time.time()
        
    def run(self):
        """Main gesture recognition loop."""
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        print(f"Gesture Recognition Server starting on port {self.port}")
        print("Press 'q' to quit")
        
        while self.running:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip for selfie view
            frame = cv2.flip(frame, 1)
            
            # Recognize gesture
            gesture_data = self.recognizer.recognize_gesture(frame)
            
            # Send gesture data
            gesture_json = {
                'gesture': gesture_data.gesture_type.value,
                'confidence': gesture_data.confidence,
                'positions': gesture_data.hand_positions,
                'timestamp': gesture_data.timestamp
            }
            self.socket.send_json(gesture_json)
            
            # Draw and display
            frame = self.recognizer.draw_landmarks(frame, gesture_data)
            
            # FPS counter
            self.fps_counter += 1
            current_time = time.time()
            if current_time - self.fps_time > 1.0:
                fps = self.fps_counter / (current_time - self.fps_time)
                self.fps_counter = 0
                self.fps_time = current_time
                cv2.putText(frame, f"FPS: {fps:.1f}", (10, 110), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            cv2.imshow('Gesture Recognition', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        self.socket.close()
        self.context.term()
    
    def stop(self):
        self.running = False

if __name__ == "__main__":
    server = GestureServer(port=5555)
    server.run()
