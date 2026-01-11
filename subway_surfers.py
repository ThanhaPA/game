"""
SUBWAY SURFERS - Gesture Controlled Edition
============================================
A complete endless runner game controlled by hand gestures!

GESTURE CONTROLS:
- ✋ OPEN PALM (Right side) → Move Right
- ✋ OPEN PALM (Left side)  → Move Left  
- ✊ FIST                    → Jump
- 👇 HAND DOWN              → Slide/Duck
- 🤏 PINCH                  → Use Power-up

Press Q to quit, SPACE to start/restart
"""

import cv2
import mediapipe as mp
import numpy as np
import pygame
import random
import threading
import time
from enum import Enum
from collections import deque

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 255, 50)
ORANGE = (255, 165, 0)
PURPLE = (150, 50, 255)
CYAN = (50, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
LIGHT_BLUE = (135, 206, 235)
TRACK_COLOR = (80, 80, 90)
BUILDING_COLORS = [(100, 100, 120), (80, 80, 100), (120, 100, 100), (90, 110, 100)]

# Lane positions
LANES = [200, 400, 600]  # Left, Center, Right
LANE_WIDTH = 150

class GestureType(Enum):
    NONE = "none"
    MOVE_LEFT = "move_left"
    MOVE_RIGHT = "move_right"
    JUMP = "jump"
    SLIDE = "slide"
    POWERUP = "powerup"

class GestureRecognizer:
    """Real-time gesture recognition for game control"""
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.current_gesture = GestureType.NONE
        self.gesture_cooldown = 0.3
        self.last_gesture_time = 0
        self.hand_x = 0.5  # Normalized hand position
        self.hand_y = 0.5
        self.gesture_history = deque(maxlen=5)
        
    def calculate_distance(self, p1, p2):
        return np.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
    
    def is_fist(self, landmarks):
        """Detect closed fist (jump)"""
        # All fingertips should be close to palm
        fingertips = [8, 12, 16, 20]  # Index, middle, ring, pinky tips
        palm = landmarks[9]
        
        all_closed = True
        for tip_idx in fingertips:
            tip = landmarks[tip_idx]
            pip = landmarks[tip_idx - 2]  # PIP joint
            if tip.y < pip.y:  # Finger extended
                all_closed = False
                break
        return all_closed
    
    def is_palm_open(self, landmarks):
        """Detect open palm (move left/right based on position)"""
        fingertips = [8, 12, 16, 20]
        palm = landmarks[9]
        
        fingers_extended = 0
        for tip_idx in fingertips:
            tip = landmarks[tip_idx]
            pip = landmarks[tip_idx - 2]
            if tip.y < pip.y:
                fingers_extended += 1
        
        return fingers_extended >= 3
    
    def is_hand_down(self, landmarks):
        """Detect hand pointing down (slide)"""
        wrist = landmarks[0]
        middle_tip = landmarks[12]
        
        # Hand is pointing down if middle finger is below wrist
        return middle_tip.y > wrist.y + 0.1
    
    def is_pinch(self, landmarks):
        """Detect pinch gesture (power-up)"""
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        distance = self.calculate_distance(thumb_tip, index_tip)
        return distance < 0.05
    
    def recognize(self, frame):
        """Process frame and return gesture"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        gesture = GestureType.NONE
        
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            landmarks = hand_landmarks.landmark
            
            # Get hand center position
            self.hand_x = landmarks[9].x
            self.hand_y = landmarks[9].y
            
            # Draw hand landmarks
            self.mp_drawing.draw_landmarks(
                frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2),
                self.mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2)
            )
            
            current_time = time.time()
            
            # Gesture priority: Pinch > Fist > Hand Down > Palm Open
            if self.is_pinch(landmarks):
                gesture = GestureType.POWERUP
            elif self.is_fist(landmarks):
                gesture = GestureType.JUMP
            elif self.is_hand_down(landmarks):
                gesture = GestureType.SLIDE
            elif self.is_palm_open(landmarks):
                # Determine left or right based on hand position
                if self.hand_x < 0.4:
                    gesture = GestureType.MOVE_LEFT
                elif self.hand_x > 0.6:
                    gesture = GestureType.MOVE_RIGHT
            
            # Add cooldown for action gestures
            if gesture in [GestureType.JUMP, GestureType.SLIDE, GestureType.POWERUP]:
                if current_time - self.last_gesture_time < self.gesture_cooldown:
                    gesture = GestureType.NONE
                else:
                    self.last_gesture_time = current_time
        
        self.current_gesture = gesture
        return gesture, frame
    
    def close(self):
        self.hands.close()


class Player:
    """Player character"""
    
    def __init__(self):
        self.lane = 1  # 0=left, 1=center, 2=right
        self.x = LANES[self.lane]
        self.y = SCREEN_HEIGHT - 150
        self.width = 50
        self.height = 80
        self.color = CYAN
        
        # Movement
        self.target_x = self.x
        self.move_speed = 15
        
        # Jump
        self.is_jumping = False
        self.jump_velocity = 0
        self.jump_power = -20
        self.gravity = 1
        self.ground_y = SCREEN_HEIGHT - 150
        
        # Slide
        self.is_sliding = False
        self.slide_timer = 0
        self.slide_duration = 30
        
        # Power-up
        self.has_shield = False
        self.shield_timer = 0
        self.magnet_active = False
        self.magnet_timer = 0
        self.score_multiplier = 1
        
        # Animation
        self.frame = 0
        self.run_frames = 0
        
    def move_left(self):
        if self.lane > 0:
            self.lane -= 1
            self.target_x = LANES[self.lane]
    
    def move_right(self):
        if self.lane < 2:
            self.lane += 1
            self.target_x = LANES[self.lane]
    
    def jump(self):
        if not self.is_jumping and not self.is_sliding:
            self.is_jumping = True
            self.jump_velocity = self.jump_power
    
    def slide(self):
        if not self.is_jumping and not self.is_sliding:
            self.is_sliding = True
            self.slide_timer = self.slide_duration
    
    def activate_shield(self):
        self.has_shield = True
        self.shield_timer = 300  # 5 seconds at 60 FPS
    
    def activate_magnet(self):
        self.magnet_active = True
        self.magnet_timer = 300
    
    def update(self):
        # Smooth lane movement
        if abs(self.x - self.target_x) > self.move_speed:
            if self.x < self.target_x:
                self.x += self.move_speed
            else:
                self.x -= self.move_speed
        else:
            self.x = self.target_x
        
        # Jump physics
        if self.is_jumping:
            self.y += self.jump_velocity
            self.jump_velocity += self.gravity
            
            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.is_jumping = False
                self.jump_velocity = 0
        
        # Slide timer
        if self.is_sliding:
            self.slide_timer -= 1
            if self.slide_timer <= 0:
                self.is_sliding = False
        
        # Power-up timers
        if self.has_shield:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.has_shield = False
        
        if self.magnet_active:
            self.magnet_timer -= 1
            if self.magnet_timer <= 0:
                self.magnet_active = False
        
        # Animation
        self.run_frames += 1
        self.frame = (self.run_frames // 5) % 4
    
    def get_rect(self):
        if self.is_sliding:
            return pygame.Rect(self.x - self.width//2, self.y + self.height//2, 
                             self.width, self.height//2)
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def draw(self, screen):
        # Draw shadow
        shadow_rect = pygame.Rect(self.x - 30, self.ground_y + self.height - 10, 60, 20)
        pygame.draw.ellipse(screen, (30, 30, 30), shadow_rect)
        
        if self.is_sliding:
            # Sliding pose
            rect = pygame.Rect(self.x - self.width//2, self.y + self.height//2, 
                             self.width + 20, self.height//2)
            pygame.draw.rect(screen, self.color, rect, border_radius=10)
            # Head
            pygame.draw.circle(screen, self.color, (self.x + 20, int(self.y + self.height//2 + 10)), 15)
        else:
            # Body
            body_rect = pygame.Rect(self.x - self.width//2, self.y + 20, self.width, self.height - 20)
            pygame.draw.rect(screen, self.color, body_rect, border_radius=8)
            
            # Head
            pygame.draw.circle(screen, self.color, (self.x, int(self.y + 15)), 20)
            
            # Eyes
            pygame.draw.circle(screen, WHITE, (self.x - 7, int(self.y + 12)), 5)
            pygame.draw.circle(screen, WHITE, (self.x + 7, int(self.y + 12)), 5)
            pygame.draw.circle(screen, BLACK, (self.x - 6, int(self.y + 13)), 2)
            pygame.draw.circle(screen, BLACK, (self.x + 8, int(self.y + 13)), 2)
            
            # Running legs animation
            leg_offset = [0, 10, 0, -10][self.frame]
            pygame.draw.rect(screen, self.color, 
                           (self.x - 15, self.y + self.height - 5 + leg_offset, 12, 20), border_radius=4)
            pygame.draw.rect(screen, self.color, 
                           (self.x + 3, self.y + self.height - 5 - leg_offset, 12, 20), border_radius=4)
        
        # Shield effect
        if self.has_shield:
            shield_alpha = 100 + int(50 * np.sin(time.time() * 10))
            shield_surface = pygame.Surface((100, 120), pygame.SRCALPHA)
            pygame.draw.ellipse(shield_surface, (*CYAN, shield_alpha), (0, 0, 100, 120), 3)
            screen.blit(shield_surface, (self.x - 50, self.y - 10))


class Obstacle:
    """Obstacle that player must avoid"""
    
    def __init__(self, lane, obstacle_type="train"):
        self.lane = lane
        self.x = LANES[lane]
        self.y = -100
        self.type = obstacle_type
        
        if obstacle_type == "train":
            self.width = 80
            self.height = 120
            self.color = RED
        elif obstacle_type == "barrier":
            self.width = 100
            self.height = 40
            self.color = ORANGE
        elif obstacle_type == "overhead":
            self.width = 120
            self.height = 30
            self.color = YELLOW
            self.y = -50
        
        self.speed = 8
    
    def update(self, game_speed):
        self.y += self.speed + game_speed
    
    def get_rect(self):
        if self.type == "overhead":
            return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def draw(self, screen):
        rect = self.get_rect()
        
        if self.type == "train":
            # Train car
            pygame.draw.rect(screen, self.color, rect, border_radius=5)
            pygame.draw.rect(screen, (200, 50, 50), rect, 3, border_radius=5)
            # Windows
            for i in range(3):
                win_rect = pygame.Rect(rect.x + 10, rect.y + 15 + i * 35, 60, 25)
                pygame.draw.rect(screen, LIGHT_BLUE, win_rect, border_radius=3)
            # Front
            pygame.draw.rect(screen, YELLOW, (rect.x + 20, rect.y + rect.height - 15, 40, 10))
            
        elif self.type == "barrier":
            # Construction barrier
            pygame.draw.rect(screen, self.color, rect, border_radius=3)
            for i in range(4):
                stripe_x = rect.x + i * 25
                pygame.draw.polygon(screen, BLACK, [
                    (stripe_x, rect.y),
                    (stripe_x + 15, rect.y),
                    (stripe_x + 25, rect.y + rect.height),
                    (stripe_x + 10, rect.y + rect.height)
                ])
                
        elif self.type == "overhead":
            # Overhead barrier (must slide under)
            pygame.draw.rect(screen, self.color, rect, border_radius=2)
            pygame.draw.rect(screen, (200, 200, 0), rect, 3, border_radius=2)
            # Warning stripes
            for i in range(6):
                pygame.draw.line(screen, BLACK, 
                               (rect.x + i * 20, rect.y),
                               (rect.x + i * 20 + 10, rect.y + rect.height), 3)


class Coin:
    """Collectible coin"""
    
    def __init__(self, lane, y_offset=0):
        self.lane = lane
        self.x = LANES[lane]
        self.y = -50 + y_offset
        self.radius = 15
        self.collected = False
        self.animation = 0
        self.speed = 8
    
    def update(self, game_speed, player=None):
        self.y += self.speed + game_speed
        self.animation += 0.2
        
        # Magnet effect
        if player and player.magnet_active and not self.collected:
            dx = player.x - self.x
            dy = player.y - self.y
            dist = np.sqrt(dx*dx + dy*dy)
            if dist < 200 and dist > 0:
                self.x += dx / dist * 10
                self.y += dy / dist * 10
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, 
                          self.radius * 2, self.radius * 2)
    
    def draw(self, screen):
        if not self.collected:
            # Spinning effect
            width = int(self.radius * abs(np.cos(self.animation)))
            if width < 3:
                width = 3
            
            # Coin
            pygame.draw.ellipse(screen, YELLOW, 
                              (self.x - width, self.y - self.radius, 
                               width * 2, self.radius * 2))
            pygame.draw.ellipse(screen, ORANGE, 
                              (self.x - width, self.y - self.radius, 
                               width * 2, self.radius * 2), 2)


class PowerUp:
    """Collectible power-up"""
    
    def __init__(self, lane, power_type="shield"):
        self.lane = lane
        self.x = LANES[lane]
        self.y = -50
        self.type = power_type
        self.radius = 25
        self.collected = False
        self.animation = 0
        self.speed = 8
        
        self.colors = {
            "shield": CYAN,
            "magnet": PURPLE,
            "multiplier": GREEN
        }
    
    def update(self, game_speed):
        self.y += self.speed + game_speed
        self.animation += 0.1
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                          self.radius * 2, self.radius * 2)
    
    def draw(self, screen):
        if not self.collected:
            color = self.colors.get(self.type, WHITE)
            
            # Glowing effect
            glow_radius = self.radius + int(5 * np.sin(self.animation * 3))
            glow_surface = pygame.Surface((glow_radius * 4, glow_radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*color, 50), 
                             (glow_radius * 2, glow_radius * 2), glow_radius * 2)
            screen.blit(glow_surface, (self.x - glow_radius * 2, self.y - glow_radius * 2))
            
            # Main circle
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 3)
            
            # Icon
            if self.type == "shield":
                # Shield icon
                points = [(self.x, self.y - 12), (self.x - 10, self.y - 5),
                         (self.x - 10, self.y + 5), (self.x, self.y + 12),
                         (self.x + 10, self.y + 5), (self.x + 10, self.y - 5)]
                pygame.draw.polygon(screen, WHITE, points, 2)
            elif self.type == "magnet":
                # Magnet icon
                pygame.draw.arc(screen, WHITE, (self.x - 10, self.y - 10, 20, 20), 
                              0, 3.14, 3)
                pygame.draw.line(screen, WHITE, (self.x - 10, self.y), (self.x - 10, self.y + 8), 3)
                pygame.draw.line(screen, WHITE, (self.x + 10, self.y), (self.x + 10, self.y + 8), 3)
            elif self.type == "multiplier":
                # 2x icon
                font = pygame.font.Font(None, 24)
                text = font.render("2X", True, WHITE)
                screen.blit(text, (self.x - 12, self.y - 8))


class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🏃 Subway Surfers - Gesture Control Edition")
        self.clock = pygame.time.Clock()
        
        # Game objects
        self.player = Player()
        self.obstacles = []
        self.coins = []
        self.powerups = []
        
        # Game state
        self.score = 0
        self.high_score = 0
        self.coins_collected = 0
        self.game_speed = 0
        self.distance = 0
        self.is_running = False
        self.game_over = False
        
        # Spawning
        self.obstacle_timer = 0
        self.coin_timer = 0
        self.powerup_timer = 0
        
        # Visual
        self.track_offset = 0
        self.buildings = self.generate_buildings()
        
        # Gesture recognition
        self.gesture_recognizer = GestureRecognizer()
        self.cap = None
        self.current_frame = None
        self.current_gesture = GestureType.NONE
        self.gesture_text = ""
        
        # Camera thread
        self.camera_running = False
        self.camera_thread = None
        
        # Fonts
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
    
    def generate_buildings(self):
        """Generate background buildings"""
        buildings = []
        for i in range(10):
            buildings.append({
                'x': i * 100 - 50,
                'width': random.randint(60, 100),
                'height': random.randint(200, 400),
                'color': random.choice(BUILDING_COLORS)
            })
        return buildings
    
    def start_camera(self):
        """Start camera capture thread"""
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera_running = True
        self.camera_thread = threading.Thread(target=self.camera_loop, daemon=True)
        self.camera_thread.start()
    
    def camera_loop(self):
        """Camera capture and gesture recognition loop"""
        while self.camera_running:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)  # Mirror
                gesture, processed_frame = self.gesture_recognizer.recognize(frame)
                self.current_gesture = gesture
                self.current_frame = processed_frame
                
                # Update gesture text
                gesture_names = {
                    GestureType.NONE: "",
                    GestureType.MOVE_LEFT: "← MOVE LEFT",
                    GestureType.MOVE_RIGHT: "MOVE RIGHT →",
                    GestureType.JUMP: "↑ JUMP",
                    GestureType.SLIDE: "↓ SLIDE",
                    GestureType.POWERUP: "⚡ POWER-UP"
                }
                self.gesture_text = gesture_names.get(gesture, "")
            
            time.sleep(0.016)  # ~60 FPS
    
    def stop_camera(self):
        """Stop camera capture"""
        self.camera_running = False
        if self.camera_thread:
            self.camera_thread.join(timeout=1)
        if self.cap:
            self.cap.release()
        self.gesture_recognizer.close()
        cv2.destroyAllWindows()
    
    def reset_game(self):
        """Reset game state"""
        self.player = Player()
        self.obstacles = []
        self.coins = []
        self.powerups = []
        self.score = 0
        self.coins_collected = 0
        self.game_speed = 0
        self.distance = 0
        self.game_over = False
        self.obstacle_timer = 0
        self.coin_timer = 0
        self.powerup_timer = 0
    
    def spawn_obstacle(self):
        """Spawn new obstacle"""
        lane = random.randint(0, 2)
        obstacle_type = random.choices(
            ["train", "barrier", "overhead"],
            weights=[50, 30, 20]
        )[0]
        self.obstacles.append(Obstacle(lane, obstacle_type))
    
    def spawn_coins(self):
        """Spawn coin pattern"""
        lane = random.randint(0, 2)
        pattern = random.choice(["line", "arc", "zigzag"])
        
        if pattern == "line":
            for i in range(5):
                self.coins.append(Coin(lane, -i * 40))
        elif pattern == "arc":
            for i in range(5):
                y_offset = -abs(i - 2) * 20 - i * 30
                self.coins.append(Coin(lane, y_offset))
        elif pattern == "zigzag":
            for i in range(5):
                l = (lane + i) % 3
                self.coins.append(Coin(l, -i * 40))
    
    def spawn_powerup(self):
        """Spawn power-up"""
        lane = random.randint(0, 2)
        power_type = random.choice(["shield", "magnet", "multiplier"])
        self.powerups.append(PowerUp(lane, power_type))
    
    def check_collisions(self):
        """Check all collisions"""
        player_rect = self.player.get_rect()
        
        # Obstacle collisions
        for obstacle in self.obstacles:
            obs_rect = obstacle.get_rect()
            
            if player_rect.colliderect(obs_rect):
                # Check if it's an overhead obstacle
                if obstacle.type == "overhead":
                    if not self.player.is_sliding:
                        if self.player.has_shield:
                            self.player.has_shield = False
                            self.obstacles.remove(obstacle)
                        else:
                            return True  # Game over
                else:
                    # Regular obstacle
                    if self.player.is_jumping and self.player.y < obstacle.y:
                        continue  # Jumped over
                    if self.player.has_shield:
                        self.player.has_shield = False
                        self.obstacles.remove(obstacle)
                    else:
                        return True  # Game over
        
        # Coin collisions
        for coin in self.coins[:]:
            if not coin.collected and player_rect.colliderect(coin.get_rect()):
                coin.collected = True
                self.coins_collected += 1
                self.score += 10 * self.player.score_multiplier
        
        # Power-up collisions
        for powerup in self.powerups[:]:
            if not powerup.collected and player_rect.colliderect(powerup.get_rect()):
                powerup.collected = True
                if powerup.type == "shield":
                    self.player.activate_shield()
                elif powerup.type == "magnet":
                    self.player.activate_magnet()
                elif powerup.type == "multiplier":
                    self.player.score_multiplier = 2
        
        return False
    
    def handle_gesture(self):
        """Handle current gesture"""
        gesture = self.current_gesture
        
        if gesture == GestureType.MOVE_LEFT:
            self.player.move_left()
        elif gesture == GestureType.MOVE_RIGHT:
            self.player.move_right()
        elif gesture == GestureType.JUMP:
            self.player.jump()
        elif gesture == GestureType.SLIDE:
            self.player.slide()
        elif gesture == GestureType.POWERUP:
            # Could trigger special ability
            pass
    
    def update(self):
        """Update game state"""
        if not self.is_running or self.game_over:
            return
        
        # Handle gestures
        self.handle_gesture()
        
        # Update player
        self.player.update()
        
        # Increase speed over time
        self.game_speed = min(self.distance / 5000, 5)
        self.distance += 1 + self.game_speed
        self.score += int(1 * self.player.score_multiplier)
        
        # Update track animation
        self.track_offset = (self.track_offset + 8 + self.game_speed) % 50
        
        # Spawn obstacles
        self.obstacle_timer += 1
        spawn_rate = max(60, 120 - int(self.game_speed * 10))
        if self.obstacle_timer >= spawn_rate:
            self.spawn_obstacle()
            self.obstacle_timer = 0
        
        # Spawn coins
        self.coin_timer += 1
        if self.coin_timer >= 80:
            self.spawn_coins()
            self.coin_timer = 0
        
        # Spawn power-ups
        self.powerup_timer += 1
        if self.powerup_timer >= 500:
            self.spawn_powerup()
            self.powerup_timer = 0
        
        # Update obstacles
        for obstacle in self.obstacles[:]:
            obstacle.update(self.game_speed)
            if obstacle.y > SCREEN_HEIGHT + 200:
                self.obstacles.remove(obstacle)
        
        # Update coins
        for coin in self.coins[:]:
            coin.update(self.game_speed, self.player)
            if coin.y > SCREEN_HEIGHT + 50 or coin.collected:
                if coin in self.coins:
                    self.coins.remove(coin)
        
        # Update power-ups
        for powerup in self.powerups[:]:
            powerup.update(self.game_speed)
            if powerup.y > SCREEN_HEIGHT + 50 or powerup.collected:
                self.powerups.remove(powerup)
        
        # Check collisions
        if self.check_collisions():
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
    
    def draw_background(self):
        """Draw game background"""
        # Sky gradient
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            color = (
                int(135 * (1 - ratio) + 50 * ratio),
                int(206 * (1 - ratio) + 50 * ratio),
                int(235 * (1 - ratio) + 80 * ratio)
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        # Buildings
        for building in self.buildings:
            rect = pygame.Rect(building['x'], SCREEN_HEIGHT - building['height'], 
                             building['width'], building['height'])
            pygame.draw.rect(self.screen, building['color'], rect)
            
            # Windows
            for row in range(building['height'] // 30):
                for col in range(building['width'] // 20):
                    if random.random() > 0.3:
                        win_color = YELLOW if random.random() > 0.5 else DARK_GRAY
                        win_rect = pygame.Rect(building['x'] + 5 + col * 20,
                                             SCREEN_HEIGHT - building['height'] + 10 + row * 30,
                                             12, 20)
                        pygame.draw.rect(self.screen, win_color, win_rect)
    
    def draw_track(self):
        """Draw the running track"""
        # Main track
        track_rect = pygame.Rect(100, SCREEN_HEIGHT - 100, SCREEN_WIDTH - 200, 150)
        pygame.draw.rect(self.screen, TRACK_COLOR, track_rect)
        
        # Lane dividers
        for i in range(1, 3):
            x = LANES[0] + i * (LANES[1] - LANES[0]) - 50
            for y in range(int(-self.track_offset), SCREEN_HEIGHT, 50):
                pygame.draw.rect(self.screen, WHITE, (x, SCREEN_HEIGHT - 100 + y % 150, 5, 30))
        
        # Track lines (moving)
        for y in range(int(-self.track_offset), 150, 50):
            pygame.draw.line(self.screen, GRAY, 
                           (100, SCREEN_HEIGHT - 100 + y),
                           (SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100 + y), 2)
    
    def draw_hud(self):
        """Draw heads-up display"""
        # Score
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        # Coins
        coin_text = self.font_small.render(f"🪙 {self.coins_collected}", True, YELLOW)
        self.screen.blit(coin_text, (20, 70))
        
        # High score
        hs_text = self.font_small.render(f"Best: {self.high_score}", True, WHITE)
        self.screen.blit(hs_text, (20, 110))
        
        # Speed indicator
        speed_text = self.font_small.render(f"Speed: {int(self.game_speed * 20)}km/h", True, WHITE)
        self.screen.blit(speed_text, (SCREEN_WIDTH - 180, 20))
        
        # Power-up indicators
        if self.player.has_shield:
            shield_text = self.font_small.render("🛡️ SHIELD", True, CYAN)
            self.screen.blit(shield_text, (SCREEN_WIDTH - 150, 60))
        
        if self.player.magnet_active:
            magnet_text = self.font_small.render("🧲 MAGNET", True, PURPLE)
            self.screen.blit(magnet_text, (SCREEN_WIDTH - 150, 100))
        
        if self.player.score_multiplier > 1:
            mult_text = self.font_small.render("2X SCORE", True, GREEN)
            self.screen.blit(mult_text, (SCREEN_WIDTH - 150, 140))
        
        # Gesture indicator
        if self.gesture_text:
            gesture_surface = self.font_medium.render(self.gesture_text, True, GREEN)
            gesture_rect = gesture_surface.get_rect(center=(SCREEN_WIDTH // 2, 50))
            pygame.draw.rect(self.screen, (0, 0, 0, 128), gesture_rect.inflate(20, 10), border_radius=10)
            self.screen.blit(gesture_surface, gesture_rect)
    
    def draw_camera_feed(self):
        """Draw small camera feed in corner"""
        if self.current_frame is not None:
            # Resize frame
            small_frame = cv2.resize(self.current_frame, (160, 120))
            small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Convert to pygame surface
            frame_surface = pygame.surfarray.make_surface(np.rot90(small_frame))
            
            # Draw border
            pygame.draw.rect(self.screen, WHITE, (SCREEN_WIDTH - 170, SCREEN_HEIGHT - 130, 164, 124), 2)
            self.screen.blit(frame_surface, (SCREEN_WIDTH - 168, SCREEN_HEIGHT - 128))
    
    def draw_start_screen(self):
        """Draw start screen"""
        # Darken background
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Title
        title = self.font_large.render("SUBWAY SURFERS", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("Gesture Control Edition", True, CYAN)
        sub_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 210))
        self.screen.blit(subtitle, sub_rect)
        
        # Instructions
        instructions = [
            "GESTURE CONTROLS:",
            "",
            "✋ Open Palm (Right) → Move Right",
            "✋ Open Palm (Left) → Move Left",
            "✊ Closed Fist → Jump",
            "👇 Hand Down → Slide/Duck",
            "",
            "Press SPACE to Start"
        ]
        
        for i, line in enumerate(instructions):
            color = GREEN if "→" in line else WHITE
            text = self.font_small.render(line, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 35))
            self.screen.blit(text, text_rect)
    
    def draw_game_over(self):
        """Draw game over screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        go_text = self.font_large.render("GAME OVER", True, RED)
        go_rect = go_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(go_text, go_rect)
        
        # Score
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(score_text, score_rect)
        
        # Coins
        coins_text = self.font_medium.render(f"Coins: {self.coins_collected}", True, YELLOW)
        coins_rect = coins_text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.screen.blit(coins_text, coins_rect)
        
        # High score
        if self.score >= self.high_score:
            hs_text = self.font_medium.render("NEW HIGH SCORE!", True, GREEN)
        else:
            hs_text = self.font_medium.render(f"Best: {self.high_score}", True, WHITE)
        hs_rect = hs_text.get_rect(center=(SCREEN_WIDTH // 2, 380))
        self.screen.blit(hs_text, hs_rect)
        
        # Restart
        restart_text = self.font_small.render("Press SPACE to Play Again", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.screen.blit(restart_text, restart_rect)
    
    def draw(self):
        """Main draw function"""
        self.draw_background()
        self.draw_track()
        
        # Draw game objects
        for coin in self.coins:
            coin.draw(self.screen)
        
        for powerup in self.powerups:
            powerup.draw(self.screen)
        
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
        
        self.player.draw(self.screen)
        
        self.draw_hud()
        self.draw_camera_feed()
        
        if not self.is_running:
            self.draw_start_screen()
        elif self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        print("\n" + "="*50)
        print("🏃 SUBWAY SURFERS - Gesture Control Edition")
        print("="*50)
        print("\nStarting camera...")
        
        self.start_camera()
        time.sleep(1)  # Wait for camera to initialize
        
        print("Camera ready! Show your hand to control the game.")
        print("\nGESTURE CONTROLS:")
        print("  ✋ Open Palm (Right side) → Move Right")
        print("  ✋ Open Palm (Left side)  → Move Left")
        print("  ✊ Closed Fist            → Jump")
        print("  👇 Hand Down              → Slide/Duck")
        print("\nPress SPACE to start, Q to quit")
        print("="*50 + "\n")
        
        running = True
        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        running = False
                    elif event.key == pygame.K_SPACE:
                        if not self.is_running or self.game_over:
                            self.reset_game()
                            self.is_running = True
                    # Keyboard fallback controls
                    elif event.key == pygame.K_LEFT:
                        self.player.move_left()
                    elif event.key == pygame.K_RIGHT:
                        self.player.move_right()
                    elif event.key == pygame.K_UP:
                        self.player.jump()
                    elif event.key == pygame.K_DOWN:
                        self.player.slide()
            
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        self.stop_camera()
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
