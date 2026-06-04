import sys
import math
import random
import pygame
from sound import SoundManager
from database import Database
from game import SnakeGame
from ui import Button, SelectionBar, draw_text_glow

class MenuParticle:
    """Soft neon bubble that floats upwards on menu pages to enhance game aesthetics."""
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.reset()
        # Initialize at a random y-position initially so bubbles don't all rise from the bottom together
        self.y = random.uniform(0, height)

    def reset(self):
        self.x = random.uniform(0, self.width)
        self.y = self.height + random.uniform(10, 60)
        self.speed = random.uniform(0.6, 2.2)
        self.size = random.uniform(2.5, 6.5)
        self.alpha = random.randint(30, 95)
        # Randomly choose neon cyan or neon green color
        self.color = random.choice([(0, 255, 136), (0, 195, 255)])

    def update(self):
        """Moves particle up and resets it when offscreen."""
        self.y -= self.speed
        if self.y < -15:
            self.reset()

    def draw(self, surface):
        """Draws the bubble with circular alpha fading."""
        if self.size <= 0:
            return
        sz = int(self.size * 2)
        p_surf = pygame.Surface((sz, sz), pygame.SRCALPHA)
        # Apply color with alpha transparency
        color_with_alpha = self.color + (self.alpha,)
        pygame.draw.circle(p_surf, color_with_alpha, (self.size, self.size), self.size)
        surface.blit(p_surf, (int(self.x - self.size), int(self.y - self.size)))


class GameApp:
    """Main application orchestrator. Controls state machine loops and visual ticks."""
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.width = 800
        self.height = 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("NEON SNAKE")
        self.clock = pygame.time.Clock()
        
        # Instantiate subcomponents
        self.sound_manager = SoundManager()
        self.db = Database()
        
        # Core configurations in memory
        self.settings = {
            "difficulty": "Medium",
            "wrap_around": False
        }
        
        self.state = "MENU"
        self.game = None
        self.running = True
        
        # Load premium system fonts
        font_choices = ["Outfit", "Segoe UI", "Arial", "sans-serif"]
        self.title_font = pygame.font.SysFont(font_choices, 64, bold=True)
        self.header_font = pygame.font.SysFont(font_choices, 40, bold=True)
        self.label_font = pygame.font.SysFont(font_choices, 24, bold=True)
        self.body_font = pygame.font.SysFont(font_choices, 18)
        self.tiny_font = pygame.font.SysFont(font_choices, 14)
        
        # Rising bubble emitters
        self.menu_particles = [MenuParticle(self.width, self.height) for _ in range(40)]
        
        # Initialize UI Buttons
        self.menu_buttons = [
            Button(self.width // 2 - 150, 240, 300, 48, "PLAY GAME", self.label_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager),
            Button(self.width // 2 - 150, 308, 300, 48, "SETTINGS", self.label_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager),
            Button(self.width // 2 - 150, 376, 300, 48, "HIGH SCORES", self.label_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager),
            Button(self.width // 2 - 150, 444, 300, 48, "EXIT GAME", self.label_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager),
        ]
        
        self.difficulty_bar = SelectionBar(self.width // 2 - 150, 205, 300, 45, ["Easy", "Medium", "Hard"], 1, self.body_font, self.sound_manager)
        self.wrap_bar = SelectionBar(self.width // 2 - 150, 305, 300, 45, ["Solid Walls", "Wrap Borders"], 0, self.body_font, self.sound_manager)
        self.sound_bar = SelectionBar(self.width // 2 - 150, 405, 300, 45, ["Audio ON", "Audio MUTED"], 0, self.body_font, self.sound_manager)
        
        self.settings_buttons = [
            Button(self.width // 2 - 100, 495, 200, 45, "SAVE & BACK", self.body_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager)
        ]
        
        self.highscore_buttons = [
            Button(self.width // 2 - 100, 500, 200, 45, "BACK TO MENU", self.body_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager)
        ]
        
        self.gameover_buttons = [
            Button(self.width // 2 - 165, 410, 150, 45, "PLAY AGAIN", self.body_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager),
            Button(self.width // 2 + 15, 410, 150, 45, "MAIN MENU", self.body_font, (32, 32, 38), (44, 44, 52), (255, 255, 255), self.sound_manager)
        ]
        
        # Cool-down steps for moving snake
        self.time_since_last_move = 0
        self.move_cooldown = 83  # default ms steps

    def start_new_game(self):
        """Reads settings and spins up a new SnakeGame session."""
        diff = self.settings["difficulty"]
        if diff == "Easy":
            self.move_cooldown = 125   # ~8 grid moves per second
        elif diff == "Medium":
            self.move_cooldown = 83    # ~12 grid moves per second
        else:
            self.move_cooldown = 55    # ~18 grid moves per second
            
        self.game = SnakeGame(self.settings, self.sound_manager, self.db)
        self.time_since_last_move = 0
        self.state = "GAME"

    def run(self):
        """Main system loop. Decoupled graphic updates at 60 FPS from movement cooldowns."""
        while self.running:
            dt = self.clock.tick(60)
            mouse_pos = pygame.mouse.get_pos()
            
            # 1. Dispatch window events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    
                if self.state == "MENU":
                    for btn in self.menu_buttons:
                        if btn.handle_event(event):
                            if btn.text == "PLAY GAME":
                                self.start_new_game()
                            elif btn.text == "SETTINGS":
                                self.state = "SETTINGS"
                            elif btn.text == "HIGH SCORES":
                                self.state = "HIGH_SCORES"
                            elif btn.text == "EXIT GAME":
                                self.running = False
                                
                elif self.state == "SETTINGS":
                    self.difficulty_bar.handle_event(event)
                    self.wrap_bar.handle_event(event)
                    if self.sound_bar.handle_event(event):
                        # Toggle and sync the sound manager state
                        self.sound_manager.toggle()
                        
                    for btn in self.settings_buttons:
                        if btn.handle_event(event):
                            # Save state
                            self.settings["difficulty"] = ["Easy", "Medium", "Hard"][self.difficulty_bar.selected_index]
                            self.settings["wrap_around"] = [False, True][self.wrap_bar.selected_index]
                            self.state = "MENU"
                            
                elif self.state == "HIGH_SCORES":
                    for btn in self.highscore_buttons:
                        if btn.handle_event(event):
                            self.state = "MENU"
                            
                elif self.state == "GAME":
                    if self.game.game_over:
                        for btn in self.gameover_buttons:
                            if btn.handle_event(event):
                                if btn.text == "PLAY AGAIN":
                                    self.start_new_game()
                                elif btn.text == "MAIN MENU":
                                    self.state = "MENU"
                    else:
                        self.game.handle_input(event)
                        # Quit shortcut on pause
                        if self.game.paused and event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                            self.state = "MENU"
                            
            # 2. Logic step runs
            if self.state == "MENU":
                for p in self.menu_particles:
                    p.update()
                for btn in self.menu_buttons:
                    btn.update(mouse_pos)
                    
            elif self.state == "SETTINGS":
                for p in self.menu_particles:
                    p.update()
                self.difficulty_bar.update(mouse_pos)
                self.wrap_bar.update(mouse_pos)
                self.sound_bar.update(mouse_pos)
                for btn in self.settings_buttons:
                    btn.update(mouse_pos)
                    
            elif self.state == "HIGH_SCORES":
                for p in self.menu_particles:
                    p.update()
                for btn in self.highscore_buttons:
                    btn.update(mouse_pos)
                    
            elif self.state == "GAME":
                # Particle decay/physics update triggers on every frame for 60 FPS fluidity
                self.game.update_fx()
                
                if self.game.game_over:
                    for btn in self.gameover_buttons:
                        btn.update(mouse_pos)
                else:
                    self.time_since_last_move += dt
                    # Move snake only at grid ticks rate
                    if self.time_since_last_move >= self.move_cooldown:
                        self.game.update()
                        self.time_since_last_move = 0
                        
            # 3. Canvas rendering
            self.draw()
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()

    def draw(self):
        """Compiles pixel screens onto buffers."""
        self.screen.fill((16, 16, 20))
        
        # Ambient grids
        if self.state in ("MENU", "SETTINGS", "HIGH_SCORES"):
            for x in range(0, self.width, 40):
                pygame.draw.line(self.screen, (22, 22, 28), (x, 0), (x, self.height), 1)
            for y in range(0, self.height, 40):
                pygame.draw.line(self.screen, (22, 22, 28), (0, y), (self.width, y), 1)
                
            for p in self.menu_particles:
                p.draw(self.screen)
                
        # Dispatch visuals
        if self.state == "MENU":
            draw_text_glow(self.screen, "NEON SNAKE", self.title_font, (255, 255, 255), (self.width // 2, 115), (0, 255, 136), 3)
            
            lbl_sub = self.body_font.render("A Premium Retro Arcade Experience", True, (135, 135, 145))
            self.screen.blit(lbl_sub, lbl_sub.get_rect(center=(self.width // 2, 172)) )
            
            for btn in self.menu_buttons:
                btn.draw(self.screen)
                
        elif self.state == "SETTINGS":
            draw_text_glow(self.screen, "SETTINGS", self.header_font, (255, 255, 255), (self.width // 2, 75), (0, 195, 255), 2.5)
            
            # Difficulty
            lbl = self.body_font.render("GAME SPEED LEVEL", True, (180, 180, 190))
            self.screen.blit(lbl, (self.width // 2 - 150, 180))
            self.difficulty_bar.draw(self.screen)
            
            # Wrapping
            lbl = self.body_font.render("WALL BOUNDARIES", True, (180, 180, 190))
            self.screen.blit(lbl, (self.width // 2 - 150, 280))
            self.wrap_bar.draw(self.screen)
            
            # Sound
            lbl = self.body_font.render("SOUND SYSTEM", True, (180, 180, 190))
            self.screen.blit(lbl, (self.width // 2 - 150, 380))
            self.sound_bar.draw(self.screen)
            
            for btn in self.settings_buttons:
                btn.draw(self.screen)
                
        elif self.state == "HIGH_SCORES":
            draw_text_glow(self.screen, "HIGH SCORES", self.header_font, (255, 255, 255), (self.width // 2, 75), (255, 204, 0), 2.5)
            
            scores = self.db.high_scores
            headers = ["RANK", "DATE", "SPEED", "SCORE"]
            offsets = [150, 280, 480, 630]
            header_y = 165
            
            for h, off in zip(headers, offsets):
                txt = self.body_font.render(h, True, (0, 255, 136))
                self.screen.blit(txt, txt.get_rect(center=(off, header_y)))
                
            pygame.draw.line(self.screen, (55, 55, 65), (100, 185), (700, 185), 1)
            
            if not scores:
                empty = self.body_font.render("No scores registered yet. Start playing!", True, (140, 140, 150))
                self.screen.blit(empty, empty.get_rect(center=(self.width // 2, 280)))
            else:
                for idx, entry in enumerate(scores):
                    y_pos = 215 + idx * 45
                    
                    rank_colors = [(255, 215, 0), (195, 195, 205), (205, 127, 50), (230, 230, 240), (230, 230, 240)]
                    color = rank_colors[idx] if idx < len(rank_colors) else (230, 230, 240)
                    
                    # Rank
                    r_txt = self.body_font.render(f"#{idx+1}", True, color)
                    self.screen.blit(r_txt, r_txt.get_rect(center=(offsets[0], y_pos)))
                    
                    # Date
                    d_txt = self.body_font.render(entry.get("date", "N/A"), True, (200, 200, 210))
                    self.screen.blit(d_txt, d_txt.get_rect(center=(offsets[1], y_pos)))
                    
                    # Speed
                    s_txt = self.body_font.render(entry.get("difficulty", "Medium").upper(), True, (0, 195, 255))
                    self.screen.blit(s_txt, s_txt.get_rect(center=(offsets[2], y_pos)))
                    
                    # Score
                    sc_txt = self.label_font.render(f"{entry.get('score', 0):04d}", True, color)
                    self.screen.blit(sc_txt, sc_txt.get_rect(center=(offsets[3], y_pos)))
                    
            for btn in self.highscore_buttons:
                btn.draw(self.screen)
                
        elif self.state == "GAME":
            self.game.draw(self.screen)
            
            # Overlay when crashed
            if self.game.game_over:
                go_overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                go_overlay.fill((10, 10, 15, 210))
                self.screen.blit(go_overlay, (0, 0))
                
                draw_text_glow(self.screen, "GAME OVER", self.title_font, (255, 51, 102), (self.width // 2, 140), (255, 51, 102), 3)
                
                sc_lbl = self.body_font.render("FINAL SCORE", True, (155, 155, 165))
                self.screen.blit(sc_lbl, sc_lbl.get_rect(center=(self.width // 2, 220)))
                
                sc_val = self.title_font.render(f"{self.game.score:04d}", True, (255, 255, 255))
                self.screen.blit(sc_val, sc_val.get_rect(center=(self.width // 2, 275)))
                
                if self.db.is_new_high_score(self.game.score):
                    # Flashing banner
                    if int(pygame.time.get_ticks() / 300) % 2 == 0:
                        hs_surf = self.body_font.render("★ NEW RECORD UNLOCKED ★", True, (255, 204, 0))
                        self.screen.blit(hs_surf, hs_surf.get_rect(center=(self.width // 2, 345)))
                        
                for btn in self.gameover_buttons:
                    btn.draw(self.screen)


if __name__ == "__main__":
    app = GameApp()
    app.run()
