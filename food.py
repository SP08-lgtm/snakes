import math
import random
import time
import pygame

class Food:
    """
    Handles spawning, updating, and drawing of game food items.
    Supports regular food and rare glowing golden food with expiration timers.
    """
    def __init__(self, grid_width, grid_height, grid_size):
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.grid_size = grid_size
        
        self.pos = (0, 0)
        self.type = "normal"  # "normal" or "golden"
        self.color = (255, 51, 102)
        self.points = 10
        
        # Golden food timing values
        self.golden_timer = 0
        self.golden_max_time = 360  # ~6 seconds at 60 FPS
        self.pulse_tick = 0.0
        
        # Spawn initially
        self.randomize_position([])

    def randomize_position(self, occupied_positions, force_golden=False):
        """Spawns food at a random unoccupied cell, determining its type."""
        # 12% chance for golden food if not forced
        if force_golden or (random.random() < 0.12):
            self.type = "golden"
            self.color = (255, 204, 0) # Neon Gold
            self.points = 50
            self.golden_timer = self.golden_max_time
        else:
            self.type = "normal"
            self.color = (255, 51, 102) # Neon Red
            self.points = 10
            self.golden_timer = 0
            
        while True:
            # Keep away from screen edges (spawn boundaries)
            x = random.randint(1, self.grid_width - 2)
            y = random.randint(1, self.grid_height - 2)
            self.pos = (x, y)
            if self.pos not in occupied_positions:
                break
        self.pulse_tick = 0.0

    def update(self):
        """Ticks down golden food timer and updates pulse scale. Returns True on expiration."""
        self.pulse_tick += 0.08
        if self.type == "golden":
            self.golden_timer -= 1
            if self.golden_timer <= 0:
                return True
        return False

    def draw(self, surface):
        """Draws food with visual glows and shiny reflections."""
        cx = self.pos[0] * self.grid_size + self.grid_size // 2
        cy = self.pos[1] * self.grid_size + self.grid_size // 2
        
        if self.type == "golden":
            # Pulsating sizing math
            pulse = math.sin(self.pulse_tick) * 2.5
            base_r = self.grid_size // 2 - 2
            r = int(base_r + pulse)
            glow_r = int(base_r + 6 + pulse * 1.2)
            
            # 1. Soft gold outer glow
            glow_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 204, 0, 45), (glow_r, glow_r), glow_r)
            surface.blit(glow_surf, (cx - glow_r, cy - glow_r))
            
            # 2. Main golden circle
            pygame.draw.circle(surface, (255, 255, 190), (cx, cy), max(2, r - 2))
            pygame.draw.circle(surface, self.color, (cx, cy), max(3, r), width=2)
            
            # 3. Floating timer bar above the food
            timer_w = int((self.golden_timer / self.golden_max_time) * self.grid_size)
            timer_rect = pygame.Rect(
                self.pos[0] * self.grid_size,
                self.pos[1] * self.grid_size - 6,
                timer_w,
                3
            )
            pygame.draw.rect(surface, (255, 204, 0), timer_rect, border_radius=1)
        else:
            # Normal food
            r = self.grid_size // 2 - 3
            glow_r = r + 5
            
            # 1. Soft red glow
            glow_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (255, 51, 102, 55), (glow_r, glow_r), glow_r)
            surface.blit(glow_surf, (cx - glow_r, cy - glow_r))
            
            # 2. Solid color core
            pygame.draw.circle(surface, self.color, (cx, cy), r)
            # 3. Glossy reflection highlight
            pygame.draw.circle(surface, (255, 255, 255), (cx - 2, cy - 2), 2)


class ObstacleManager:
    """Manages static danger blocks on the board (Hard difficulty mode)."""
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.obstacles = []

    def generate_obstacles(self, count, occupied_positions, grid_width, grid_height):
        """Generates static obstacles safely spaced from snake spawn area."""
        self.obstacles = []
        for _ in range(count):
            while True:
                x = random.randint(1, grid_width - 2)
                y = random.randint(1, grid_height - 2)
                
                # Verify safe distance from starting snake center (grid_width//2, grid_height//2)
                dx = abs(x - grid_width // 2)
                dy = abs(y - grid_height // 2)
                
                if ((x, y) not in occupied_positions and 
                    (x, y) not in self.obstacles and 
                    (dx > 3 or dy > 3)):
                    self.obstacles.append((x, y))
                    break

    def draw(self, surface):
        """Draws metallic styled obstacle blocks with blinking alert bulbs."""
        current_time = time.time()
        
        for obs in self.obstacles:
            # Square rect with margin
            rect = pygame.Rect(
                obs[0] * self.grid_size + 2,
                obs[1] * self.grid_size + 2,
                self.grid_size - 4,
                self.grid_size - 4
            )
            
            # Block base
            pygame.draw.rect(surface, (45, 50, 60), rect, border_radius=4)
            # Metallic edge highlight
            pygame.draw.rect(surface, (100, 110, 125), rect, width=2, border_radius=4)
            
            # Hazard stripes
            x, y = rect.x, rect.y
            w, h = rect.width, rect.height
            pygame.draw.line(surface, (100, 110, 125), (x + 3, y + h - 3), (x + w - 3, y + 3), width=2)
            
            # Warning blinker (flash once per second)
            if int(current_time * 2) % 2 == 0:
                pygame.draw.circle(surface, (255, 60, 60), rect.center, 2.5)
            else:
                pygame.draw.circle(surface, (100, 20, 20), rect.center, 2)
