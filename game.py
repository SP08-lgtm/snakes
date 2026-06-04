import random
import pygame
from snake import Snake
from food import Food, ObstacleManager
from particle import ParticleSystem
from ui import FloatingTextManager, draw_text_glow
from sound import SoundManager
from database import Database

class SnakeGame:
    """
    Core gameplay engine. Manages coordinate transformations,
    input routing, entity collision detection, screen-shake FX,
    and board rendering partitions.
    """
    def __init__(self, settings, sound_manager, db):
        self.settings = settings  # Config dict: difficulty, wrap_around, etc.
        self.sound_manager = sound_manager
        self.db = db
        
        self.width = 800
        self.height = 600
        self.header_height = 60
        self.grid_size = 20
        
        # Grid boundaries
        self.cols = self.width // self.grid_size                         # 40 columns
        self.rows = (self.height - self.header_height) // self.grid_size  # 27 rows
        
        # Dynamic fonts
        self.font_score = pygame.font.SysFont("Outfit", 26, bold=True)
        self.font_label = pygame.font.SysFont("Outfit", 14, bold=True)
        self.font_overlay = pygame.font.SysFont("Outfit", 16)
        
        self.reset_game()

    def reset_game(self):
        """Restores original gameplay states and generates obstacle maps."""
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # Instantiate entities
        self.snake = Snake(self.cols // 4, self.rows // 2, self.grid_size)
        self.food = Food(self.cols, self.rows, self.grid_size)
        self.obstacle_manager = ObstacleManager(self.grid_size)
        
        # Populate obstacles based on selected difficulty settings
        if self.settings["difficulty"] == "Hard":
            self.obstacle_manager.generate_obstacles(14, self.snake.body + [self.food.pos], self.cols, self.rows)
        elif self.settings["difficulty"] == "Medium":
            self.obstacle_manager.generate_obstacles(6, self.snake.body + [self.food.pos], self.cols, self.rows)
            
        self.particles = ParticleSystem()
        self.floating_texts = FloatingTextManager()
        
        # visual feedback states
        self.shake_amount = 0.0
        self.shake_decay = 0.85
        self.flash_alpha = 0

    def handle_input(self, event):
        """Routes keyboard events into snake navigation directions."""
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.snake.change_direction((0, -1))
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.snake.change_direction((0, 1))
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.snake.change_direction((-1, 0))
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.snake.change_direction((1, 0))
            elif event.key == pygame.K_ESCAPE:
                self.paused = not self.paused
                self.sound_manager.play("click")

    def update_fx(self):
        """Updates particle systems, floating score popups, camera shake, and flash decays at 60 FPS."""
        self.particles.update()
        self.floating_texts.update()
        
        if self.shake_amount > 0.1:
            self.shake_amount *= self.shake_decay
        else:
            self.shake_amount = 0.0
            
        self.flash_alpha = max(0, self.flash_alpha - 12)

    def update(self):
        """Steps forward gameplay logic, food timers, and snake movement at movement tick rate."""
        if self.paused or self.game_over:
            return
            
        # Check if golden food timers expired
        golden_expired = self.food.update()
        if golden_expired:
            # Emit fade burst particles at the golden food location
            fx_x = self.food.pos[0] * self.grid_size + self.grid_size // 2
            fx_y = self.food.pos[1] * self.grid_size + self.grid_size // 2 + self.header_height
            self.particles.create_burst(fx_x, fx_y, (255, 204, 0), count=8, speed_range=(1.0, 3.0))
            
            # Re-spawn regular food
            self.food.randomize_position(self.snake.body + self.obstacle_manager.obstacles, force_golden=False)
            
        # Advance snake
        self.snake.move(self.settings["wrap_around"], self.cols, self.rows)
        
        # Check collision crashes (walls, self, or static blocks)
        if self.snake.check_collision(self.settings["wrap_around"], self.cols, self.rows, self.obstacle_manager.obstacles):
            self.sound_manager.play("crash")
            self.shake_amount = 18.0
            self.flash_alpha = 180  # Solid crimson visual screen shock
            
            # Major blast particles
            hx = self.snake.body[0][0] * self.grid_size + self.grid_size // 2
            hy = self.snake.body[0][1] * self.grid_size + self.grid_size // 2 + self.header_height
            self.particles.create_burst(hx, hy, (0, 255, 136), count=45, speed_range=(2.5, 7.5), gravity=0.2, drag=0.96)
            self.particles.create_burst(hx, hy, (255, 51, 102), count=15, speed_range=(1.5, 5.5), gravity=0.15, drag=0.96)
            
            self.game_over = True
            self.db.save_score(self.score, self.settings["difficulty"])
            return
            
        # Check food consumption
        head = self.snake.body[0]
        if head == self.food.pos:
            pts = self.food.points
            self.score += pts
            
            # Growth rates: golden food grants double size extension
            self.snake.grow(1 if self.food.type == "normal" else 2)
            
            # Trigger sound and particle bursts
            fx_x = self.food.pos[0] * self.grid_size + self.grid_size // 2
            fx_y = self.food.pos[1] * self.grid_size + self.grid_size // 2 + self.header_height
            
            if self.food.type == "golden":
                self.sound_manager.play("golden_spawn") # Chime tone
                self.shake_amount = 6.0
                self.particles.create_burst(fx_x, fx_y, (255, 204, 0), count=25, speed_range=(2.0, 5.5), gravity=0.1, size_range=(4, 8))
                self.floating_texts.add_popup(fx_x, fx_y - 15, f"+{pts}", (255, 204, 0), self.font_score)
            else:
                self.sound_manager.play("eat")          # Pop tone
                self.shake_amount = 3.0
                self.particles.create_burst(fx_x, fx_y, (255, 51, 102), count=14, speed_range=(1.5, 4.0), gravity=0.12)
                self.floating_texts.add_popup(fx_x, fx_y - 15, f"+{pts}", (255, 51, 102), self.font_score)
                
            # Cycle food positions
            self.food.randomize_position(self.snake.body + self.obstacle_manager.obstacles)
            
            # Chime if the newly rolled item happens to be golden
            if self.food.type == "golden":
                self.sound_manager.play("golden_spawn")

    def draw(self, screen):
        """Pre-renders board onto local surface and offsets it to simulate screen shake."""
        # Visual camera shake offsets
        dx, dy = 0, 0
        if self.shake_amount > 0.1:
            dx = int(random.uniform(-self.shake_amount, self.shake_amount))
            dy = int(random.uniform(-self.shake_amount, self.shake_amount))
            
        # Draw scene onto temporary canvas
        game_surf = pygame.Surface((self.width, self.height))
        game_surf.fill((18, 18, 22))  # Slate background
        
        # Grid guidelines
        board_rect = pygame.Rect(0, self.header_height, self.width, self.height - self.header_height)
        for c in range(self.cols + 1):
            pygame.draw.line(game_surf, (26, 26, 32), (c * self.grid_size, self.header_height), (c * self.grid_size, self.height), 1)
        for r in range(self.rows + 1):
            pygame.draw.line(game_surf, (26, 26, 32), (0, self.header_height + r * self.grid_size), (self.width, self.header_height + r * self.grid_size), 1)
            
        # Board borders
        pygame.draw.rect(game_surf, (38, 38, 48), board_rect, width=2)
        
        # Render entities relative to board surface origin, then offset-blit
        board_canvas = pygame.Surface((self.width, self.height - self.header_height), pygame.SRCALPHA)
        
        self.obstacle_manager.draw(board_canvas)
        self.food.draw(board_canvas)
        self.snake.draw(board_canvas)
        self.particles.draw(board_canvas)
        self.floating_texts.draw(board_canvas)
        
        game_surf.blit(board_canvas, (0, self.header_height))
        
        # Draw stats header panel
        header_rect = pygame.Rect(0, 0, self.width, self.header_height)
        pygame.draw.rect(game_surf, (28, 28, 34), header_rect)
        pygame.draw.line(game_surf, (0, 255, 136), (0, self.header_height), (self.width, self.header_height), 2)
        
        # Score Widget
        lbl_score = self.font_label.render("SCORE", True, (130, 130, 140))
        val_score = self.font_score.render(f"{self.score:04d}", True, (255, 255, 255))
        game_surf.blit(lbl_score, (25, 8))
        game_surf.blit(val_score, (25, 24))
        
        # Difficulty Widget
        lbl_diff = self.font_label.render("LEVEL", True, (130, 130, 140))
        val_diff = self.font_score.render(f"{self.settings['difficulty'].upper()}", True, (0, 255, 136))
        game_surf.blit(lbl_diff, (180, 8))
        game_surf.blit(val_diff, (180, 24))
        
        # Wall Mode Widget
        lbl_wall = self.font_label.render("WALLS", True, (130, 130, 140))
        wrap_txt = "WRAPPING" if self.settings["wrap_around"] else "SOLID"
        wrap_col = (0, 195, 255) if self.settings["wrap_around"] else (255, 80, 80)
        val_wall = self.font_score.render(wrap_txt, True, wrap_col)
        game_surf.blit(lbl_wall, (340, 8))
        game_surf.blit(val_wall, (340, 24))
        
        # Record High Score Widget
        lbl_high = self.font_label.render("RECORD", True, (130, 130, 140))
        db_high = self.db.high_scores[0]["score"] if self.db.high_scores else 0
        val_high = self.font_score.render(f"{max(db_high, self.score):04d}", True, (255, 204, 0))
        game_surf.blit(lbl_high, (520, 8))
        game_surf.blit(val_high, (520, 24))
        
        # Sound Status Indicator
        snd_txt = "AUDIO: ACTIVE" if self.sound_manager.enabled else "AUDIO: MUTED"
        snd_col = (0, 255, 136) if self.sound_manager.enabled else (110, 110, 120)
        snd_surf = self.font_label.render(snd_txt, True, snd_col)
        snd_rect = snd_surf.get_rect(right=self.width - 25, center=(self.width - 80, self.header_height // 2))
        game_surf.blit(snd_surf, snd_rect)
        
        # Crimson edge crash flash
        if self.flash_alpha > 0:
            flash_canvas = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            flash_canvas.fill((255, 51, 102, self.flash_alpha))
            game_surf.blit(flash_canvas, (0, 0))
            
        # Draw translucent pause screens
        if self.paused:
            pause_canvas = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pause_canvas.fill((10, 10, 15, 195))
            game_surf.blit(pause_canvas, (0, 0))
            
            draw_text_glow(game_surf, "PAUSED", pygame.font.SysFont("Outfit", 54, bold=True), (255, 255, 255), (self.width // 2, self.height // 2 - 35), (0, 255, 136), 3)
            
            lbl_esc = self.font_overlay.render("Press ESC to Resume   |   Press Q to Main Menu", True, (160, 160, 175))
            esc_rect = lbl_esc.get_rect(center=(self.width // 2, self.height // 2 + 30))
            game_surf.blit(lbl_esc, esc_rect)
            
        # Render the final game surface with shake offsets
        screen.blit(game_surf, (dx, dy))
