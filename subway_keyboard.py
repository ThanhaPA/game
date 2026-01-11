"""
SUBWAY SURFERS - Keyboard Edition
==================================
Play with keyboard controls (no camera needed)!

CONTROLS:
- ← LEFT ARROW  → Move Left
- → RIGHT ARROW → Move Right
- ↑ UP ARROW    → Jump
- ↓ DOWN ARROW  → Slide/Duck
- SPACE         → Start / Restart
- Q             → Quit
"""

import pygame
import random
import numpy as np
import time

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
LANES = [200, 400, 600]
LANE_WIDTH = 150


class Player:
    def __init__(self):
        self.lane = 1
        self.x = LANES[self.lane]
        self.y = SCREEN_HEIGHT - 150
        self.width = 50
        self.height = 80
        self.color = CYAN
        
        self.target_x = self.x
        self.move_speed = 15
        
        self.is_jumping = False
        self.jump_velocity = 0
        self.jump_power = -20
        self.gravity = 1
        self.ground_y = SCREEN_HEIGHT - 150
        
        self.is_sliding = False
        self.slide_timer = 0
        self.slide_duration = 30
        
        self.has_shield = False
        self.shield_timer = 0
        self.magnet_active = False
        self.magnet_timer = 0
        self.score_multiplier = 1
        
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
        self.shield_timer = 300
    
    def activate_magnet(self):
        self.magnet_active = True
        self.magnet_timer = 300
    
    def update(self):
        if abs(self.x - self.target_x) > self.move_speed:
            if self.x < self.target_x:
                self.x += self.move_speed
            else:
                self.x -= self.move_speed
        else:
            self.x = self.target_x
        
        if self.is_jumping:
            self.y += self.jump_velocity
            self.jump_velocity += self.gravity
            
            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.is_jumping = False
                self.jump_velocity = 0
        
        if self.is_sliding:
            self.slide_timer -= 1
            if self.slide_timer <= 0:
                self.is_sliding = False
        
        if self.has_shield:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.has_shield = False
        
        if self.magnet_active:
            self.magnet_timer -= 1
            if self.magnet_timer <= 0:
                self.magnet_active = False
        
        self.run_frames += 1
        self.frame = (self.run_frames // 5) % 4
    
    def get_rect(self):
        if self.is_sliding:
            return pygame.Rect(self.x - self.width//2, self.y + self.height//2, 
                             self.width, self.height//2)
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def draw(self, screen):
        shadow_rect = pygame.Rect(self.x - 30, self.ground_y + self.height - 10, 60, 20)
        pygame.draw.ellipse(screen, (30, 30, 30), shadow_rect)
        
        if self.is_sliding:
            rect = pygame.Rect(self.x - self.width//2, self.y + self.height//2, 
                             self.width + 20, self.height//2)
            pygame.draw.rect(screen, self.color, rect, border_radius=10)
            pygame.draw.circle(screen, self.color, (self.x + 20, int(self.y + self.height//2 + 10)), 15)
        else:
            body_rect = pygame.Rect(self.x - self.width//2, self.y + 20, self.width, self.height - 20)
            pygame.draw.rect(screen, self.color, body_rect, border_radius=8)
            pygame.draw.circle(screen, self.color, (self.x, int(self.y + 15)), 20)
            pygame.draw.circle(screen, WHITE, (self.x - 7, int(self.y + 12)), 5)
            pygame.draw.circle(screen, WHITE, (self.x + 7, int(self.y + 12)), 5)
            pygame.draw.circle(screen, BLACK, (self.x - 6, int(self.y + 13)), 2)
            pygame.draw.circle(screen, BLACK, (self.x + 8, int(self.y + 13)), 2)
            
            leg_offset = [0, 10, 0, -10][self.frame]
            pygame.draw.rect(screen, self.color, 
                           (self.x - 15, self.y + self.height - 5 + leg_offset, 12, 20), border_radius=4)
            pygame.draw.rect(screen, self.color, 
                           (self.x + 3, self.y + self.height - 5 - leg_offset, 12, 20), border_radius=4)
        
        if self.has_shield:
            shield_alpha = 100 + int(50 * np.sin(time.time() * 10))
            shield_surface = pygame.Surface((100, 120), pygame.SRCALPHA)
            pygame.draw.ellipse(shield_surface, (*CYAN, shield_alpha), (0, 0, 100, 120), 3)
            screen.blit(shield_surface, (self.x - 50, self.y - 10))


class Obstacle:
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
        return pygame.Rect(self.x - self.width//2, self.y, self.width, self.height)
    
    def draw(self, screen):
        rect = self.get_rect()
        
        if self.type == "train":
            pygame.draw.rect(screen, self.color, rect, border_radius=5)
            pygame.draw.rect(screen, (200, 50, 50), rect, 3, border_radius=5)
            for i in range(3):
                win_rect = pygame.Rect(rect.x + 10, rect.y + 15 + i * 35, 60, 25)
                pygame.draw.rect(screen, LIGHT_BLUE, win_rect, border_radius=3)
            pygame.draw.rect(screen, YELLOW, (rect.x + 20, rect.y + rect.height - 15, 40, 10))
            
        elif self.type == "barrier":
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
            pygame.draw.rect(screen, self.color, rect, border_radius=2)
            pygame.draw.rect(screen, (200, 200, 0), rect, 3, border_radius=2)
            for i in range(6):
                pygame.draw.line(screen, BLACK, 
                               (rect.x + i * 20, rect.y),
                               (rect.x + i * 20 + 10, rect.y + rect.height), 3)


class Coin:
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
            width = int(self.radius * abs(np.cos(self.animation)))
            if width < 3:
                width = 3
            pygame.draw.ellipse(screen, YELLOW, 
                              (self.x - width, self.y - self.radius, 
                               width * 2, self.radius * 2))
            pygame.draw.ellipse(screen, ORANGE, 
                              (self.x - width, self.y - self.radius, 
                               width * 2, self.radius * 2), 2)


class PowerUp:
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
            
            glow_radius = self.radius + int(5 * np.sin(self.animation * 3))
            glow_surface = pygame.Surface((glow_radius * 4, glow_radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*color, 50), 
                             (glow_radius * 2, glow_radius * 2), glow_radius * 2)
            screen.blit(glow_surface, (self.x - glow_radius * 2, self.y - glow_radius * 2))
            
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 3)
            
            if self.type == "shield":
                points = [(self.x, self.y - 12), (self.x - 10, self.y - 5),
                         (self.x - 10, self.y + 5), (self.x, self.y + 12),
                         (self.x + 10, self.y + 5), (self.x + 10, self.y - 5)]
                pygame.draw.polygon(screen, WHITE, points, 2)
            elif self.type == "magnet":
                pygame.draw.arc(screen, WHITE, (self.x - 10, self.y - 10, 20, 20), 
                              0, 3.14, 3)
                pygame.draw.line(screen, WHITE, (self.x - 10, self.y), (self.x - 10, self.y + 8), 3)
                pygame.draw.line(screen, WHITE, (self.x + 10, self.y), (self.x + 10, self.y + 8), 3)
            elif self.type == "multiplier":
                font = pygame.font.Font(None, 24)
                text = font.render("2X", True, WHITE)
                screen.blit(text, (self.x - 12, self.y - 8))


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🏃 Subway Surfers - Keyboard Edition")
        self.clock = pygame.time.Clock()
        
        self.player = Player()
        self.obstacles = []
        self.coins = []
        self.powerups = []
        
        self.score = 0
        self.high_score = 0
        self.coins_collected = 0
        self.game_speed = 0
        self.distance = 0
        self.is_running = False
        self.game_over = False
        
        self.obstacle_timer = 0
        self.coin_timer = 0
        self.powerup_timer = 0
        
        self.track_offset = 0
        self.buildings = self.generate_buildings()
        
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
    
    def generate_buildings(self):
        buildings = []
        for i in range(10):
            buildings.append({
                'x': i * 100 - 50,
                'width': random.randint(60, 100),
                'height': random.randint(200, 400),
                'color': random.choice(BUILDING_COLORS)
            })
        return buildings
    
    def reset_game(self):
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
        lane = random.randint(0, 2)
        obstacle_type = random.choices(
            ["train", "barrier", "overhead"],
            weights=[50, 30, 20]
        )[0]
        self.obstacles.append(Obstacle(lane, obstacle_type))
    
    def spawn_coins(self):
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
        lane = random.randint(0, 2)
        power_type = random.choice(["shield", "magnet", "multiplier"])
        self.powerups.append(PowerUp(lane, power_type))
    
    def check_collisions(self):
        player_rect = self.player.get_rect()
        
        for obstacle in self.obstacles:
            obs_rect = obstacle.get_rect()
            
            if player_rect.colliderect(obs_rect):
                if obstacle.type == "overhead":
                    if not self.player.is_sliding:
                        if self.player.has_shield:
                            self.player.has_shield = False
                            self.obstacles.remove(obstacle)
                        else:
                            return True
                else:
                    if self.player.is_jumping and self.player.y < obstacle.y:
                        continue
                    if self.player.has_shield:
                        self.player.has_shield = False
                        self.obstacles.remove(obstacle)
                    else:
                        return True
        
        for coin in self.coins[:]:
            if not coin.collected and player_rect.colliderect(coin.get_rect()):
                coin.collected = True
                self.coins_collected += 1
                self.score += 10 * self.player.score_multiplier
        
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
    
    def update(self):
        if not self.is_running or self.game_over:
            return
        
        self.player.update()
        
        self.game_speed = min(self.distance / 5000, 5)
        self.distance += 1 + self.game_speed
        self.score += int(1 * self.player.score_multiplier)
        
        self.track_offset = (self.track_offset + 8 + self.game_speed) % 50
        
        self.obstacle_timer += 1
        spawn_rate = max(60, 120 - int(self.game_speed * 10))
        if self.obstacle_timer >= spawn_rate:
            self.spawn_obstacle()
            self.obstacle_timer = 0
        
        self.coin_timer += 1
        if self.coin_timer >= 80:
            self.spawn_coins()
            self.coin_timer = 0
        
        self.powerup_timer += 1
        if self.powerup_timer >= 500:
            self.spawn_powerup()
            self.powerup_timer = 0
        
        for obstacle in self.obstacles[:]:
            obstacle.update(self.game_speed)
            if obstacle.y > SCREEN_HEIGHT + 200:
                self.obstacles.remove(obstacle)
        
        for coin in self.coins[:]:
            coin.update(self.game_speed, self.player)
            if coin.y > SCREEN_HEIGHT + 50 or coin.collected:
                if coin in self.coins:
                    self.coins.remove(coin)
        
        for powerup in self.powerups[:]:
            powerup.update(self.game_speed)
            if powerup.y > SCREEN_HEIGHT + 50 or powerup.collected:
                self.powerups.remove(powerup)
        
        if self.check_collisions():
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
    
    def draw_background(self):
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            color = (
                int(135 * (1 - ratio) + 50 * ratio),
                int(206 * (1 - ratio) + 50 * ratio),
                int(235 * (1 - ratio) + 80 * ratio)
            )
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        
        for building in self.buildings:
            rect = pygame.Rect(building['x'], SCREEN_HEIGHT - building['height'], 
                             building['width'], building['height'])
            pygame.draw.rect(self.screen, building['color'], rect)
            
            for row in range(building['height'] // 30):
                for col in range(building['width'] // 20):
                    if random.random() > 0.3:
                        win_color = YELLOW if random.random() > 0.5 else DARK_GRAY
                        win_rect = pygame.Rect(building['x'] + 5 + col * 20,
                                             SCREEN_HEIGHT - building['height'] + 10 + row * 30,
                                             12, 20)
                        pygame.draw.rect(self.screen, win_color, win_rect)
    
    def draw_track(self):
        track_rect = pygame.Rect(100, SCREEN_HEIGHT - 100, SCREEN_WIDTH - 200, 150)
        pygame.draw.rect(self.screen, TRACK_COLOR, track_rect)
        
        for i in range(1, 3):
            x = LANES[0] + i * (LANES[1] - LANES[0]) - 50
            for y in range(int(-self.track_offset), SCREEN_HEIGHT, 50):
                pygame.draw.rect(self.screen, WHITE, (x, SCREEN_HEIGHT - 100 + y % 150, 5, 30))
        
        for y in range(int(-self.track_offset), 150, 50):
            pygame.draw.line(self.screen, GRAY, 
                           (100, SCREEN_HEIGHT - 100 + y),
                           (SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100 + y), 2)
    
    def draw_hud(self):
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        coin_text = self.font_small.render(f"Coins: {self.coins_collected}", True, YELLOW)
        self.screen.blit(coin_text, (20, 70))
        
        hs_text = self.font_small.render(f"Best: {self.high_score}", True, WHITE)
        self.screen.blit(hs_text, (20, 110))
        
        speed_text = self.font_small.render(f"Speed: {int(self.game_speed * 20)}km/h", True, WHITE)
        self.screen.blit(speed_text, (SCREEN_WIDTH - 180, 20))
        
        if self.player.has_shield:
            shield_text = self.font_small.render("SHIELD", True, CYAN)
            self.screen.blit(shield_text, (SCREEN_WIDTH - 120, 60))
        
        if self.player.magnet_active:
            magnet_text = self.font_small.render("MAGNET", True, PURPLE)
            self.screen.blit(magnet_text, (SCREEN_WIDTH - 120, 100))
        
        if self.player.score_multiplier > 1:
            mult_text = self.font_small.render("2X SCORE", True, GREEN)
            self.screen.blit(mult_text, (SCREEN_WIDTH - 140, 140))
    
    def draw_start_screen(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        title = self.font_large.render("SUBWAY SURFERS", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_medium.render("Keyboard Edition", True, CYAN)
        sub_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 210))
        self.screen.blit(subtitle, sub_rect)
        
        instructions = [
            "KEYBOARD CONTROLS:",
            "",
            "LEFT ARROW  - Move Left",
            "RIGHT ARROW - Move Right", 
            "UP ARROW    - Jump",
            "DOWN ARROW  - Slide/Duck",
            "",
            "Press SPACE to Start!"
        ]
        
        for i, line in enumerate(instructions):
            color = GREEN if "-" in line else WHITE
            text = self.font_small.render(line, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 35))
            self.screen.blit(text, text_rect)
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        go_text = self.font_large.render("GAME OVER", True, RED)
        go_rect = go_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(go_text, go_rect)
        
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(score_text, score_rect)
        
        coins_text = self.font_medium.render(f"Coins: {self.coins_collected}", True, YELLOW)
        coins_rect = coins_text.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.screen.blit(coins_text, coins_rect)
        
        if self.score >= self.high_score:
            hs_text = self.font_medium.render("NEW HIGH SCORE!", True, GREEN)
        else:
            hs_text = self.font_medium.render(f"Best: {self.high_score}", True, WHITE)
        hs_rect = hs_text.get_rect(center=(SCREEN_WIDTH // 2, 380))
        self.screen.blit(hs_text, hs_rect)
        
        restart_text = self.font_small.render("Press SPACE to Play Again", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.screen.blit(restart_text, restart_rect)
    
    def draw(self):
        self.draw_background()
        self.draw_track()
        
        for coin in self.coins:
            coin.draw(self.screen)
        
        for powerup in self.powerups:
            powerup.draw(self.screen)
        
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
        
        self.player.draw(self.screen)
        self.draw_hud()
        
        if not self.is_running:
            self.draw_start_screen()
        elif self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        print("\n" + "="*50)
        print("🏃 SUBWAY SURFERS - Keyboard Edition")
        print("="*50)
        print("\nCONTROLS:")
        print("  ← LEFT   - Move Left")
        print("  → RIGHT  - Move Right")
        print("  ↑ UP     - Jump")
        print("  ↓ DOWN   - Slide")
        print("  SPACE    - Start/Restart")
        print("  Q        - Quit")
        print("="*50 + "\n")
        
        running = True
        while running:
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
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
