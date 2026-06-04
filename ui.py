import math
import pygame

def draw_text_glow(surface, text, font, color, center, glow_color=(0, 255, 136), glow_strength=2):
    """
    Renders text with a glowing outline by drawing faint offset shadows
    and then layering the primary text on top.
    """
    cx, cy = center
    
    # Render soft shadow layers for glow
    for dx in range(-glow_strength, glow_strength + 1):
        for dy in range(-glow_strength, glow_strength + 1):
            if dx == 0 and dy == 0:
                continue
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > glow_strength:
                continue
            
            # Draw glow shadow
            glow_surf = font.render(text, True, glow_color)
            alpha = int(140 * (1.0 - dist / (glow_strength + 0.5)))
            glow_surf.set_alpha(alpha)
            
            r = glow_surf.get_rect(center=(cx + dx, cy + dy))
            surface.blit(glow_surf, r)
            
    # Draw primary text on top
    fg_surf = font.render(text, True, color)
    r = fg_surf.get_rect(center=center)
    surface.blit(fg_surf, r)


class Button:
    """
    Interactive Button with rounded corners, glowing outline,
    sound triggers, and smooth scale transitions on hover.
    """
    def __init__(self, x, y, width, height, text, font, base_color, hover_color, text_color, sound_manager=None, border_radius=12):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.base_color = pygame.Color(base_color)
        self.hover_color = pygame.Color(hover_color)
        self.text_color = pygame.Color(text_color)
        self.sound_manager = sound_manager
        self.border_radius = border_radius
        
        self.is_hovered = False
        self.scale = 1.0
        self.target_scale = 1.0

    def update(self, mouse_pos):
        """Updates hover states and scale animations."""
        was_hovered = self.is_hovered
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
        if self.is_hovered:
            self.target_scale = 1.04
            if not was_hovered and self.sound_manager:
                self.sound_manager.play("hover")
        else:
            self.target_scale = 1.0
            
        # Smooth interpolation for scaling effect
        self.scale += (self.target_scale - self.scale) * 0.25

    def draw(self, surface):
        """Renders the button with current animation scale."""
        # Calculate scaled dimensions
        cx, cy = self.rect.center
        w = int(self.rect.width * self.scale)
        h = int(self.rect.height * self.scale)
        draw_rect = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
        
        # Color transition
        color = self.hover_color if self.is_hovered else self.base_color
        
        # Background
        pygame.draw.rect(surface, color, draw_rect, border_radius=self.border_radius)
        
        # Glowing border
        border_color = (0, 255, 136) if self.is_hovered else (70, 70, 75)
        border_width = 2 if self.is_hovered else 1
        pygame.draw.rect(surface, border_color, draw_rect, width=border_width, border_radius=self.border_radius)
        
        # Text
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        """Checks if the button was clicked."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered:
                if self.sound_manager:
                    self.sound_manager.play("click")
                return True
        return False


class SelectionBar:
    """
    Horizontal selector widget for settings options.
    Draws options in a line with a glowing box around the active selection.
    """
    def __init__(self, x, y, width, height, options, current_index, font, sound_manager=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.options = options
        self.selected_index = current_index
        self.font = font
        self.sound_manager = sound_manager
        
        self.hovered_index = -1
        
        # Determine button widths
        self.num_options = len(options)
        self.opt_width = width / self.num_options

    def update(self, mouse_pos):
        """Checks which option is being hovered."""
        if self.rect.collidepoint(mouse_pos):
            relative_x = mouse_pos[0] - self.rect.x
            self.hovered_index = int(relative_x // self.opt_width)
        else:
            self.hovered_index = -1

    def draw(self, surface):
        """Draws the bar, selection highlight, and options."""
        # Draw background container
        pygame.draw.rect(surface, (25, 25, 30), self.rect, border_radius=10)
        pygame.draw.rect(surface, (50, 50, 55), self.rect, width=1, border_radius=10)
        
        # Draw active selection indicator (glowing neon block)
        sel_rect = pygame.Rect(
            self.rect.x + self.selected_index * self.opt_width + 4,
            self.rect.y + 4,
            self.opt_width - 8,
            self.rect.height - 8
        )
        pygame.draw.rect(surface, (0, 75, 45), sel_rect, border_radius=8)
        pygame.draw.rect(surface, (0, 255, 136), sel_rect, width=2, border_radius=8)
        
        # Draw text labels
        for idx, opt in enumerate(self.options):
            opt_rect = pygame.Rect(
                self.rect.x + idx * self.opt_width,
                self.rect.y,
                self.opt_width,
                self.rect.height
            )
            
            # Color label depending on state
            if idx == self.selected_index:
                color = (255, 255, 255)
            elif idx == self.hovered_index:
                color = (0, 255, 136)
            else:
                color = (150, 150, 160)
                
            text_surf = self.font.render(opt, True, color)
            text_rect = text_surf.get_rect(center=opt_rect.center)
            surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        """Handles mouse click selection updates."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered_index != -1 and self.hovered_index != self.selected_index:
                self.selected_index = self.hovered_index
                if self.sound_manager:
                    self.sound_manager.play("click")
                return True
        return False


class FloatingText:
    """Text popup that floats upwards and fades out over time (e.g. +10)."""
    def __init__(self, x, y, text, color, font, speed_y=-1.5, lifetime=35):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = pygame.Color(color)
        self.font = font
        self.vy = speed_y
        self.lifetime = lifetime
        self.max_lifetime = lifetime

    def update(self):
        """Updates position and decreases lifetime."""
        self.y += self.vy
        self.lifetime -= 1

    def draw(self, surface):
        """Renders the fading text."""
        if self.lifetime <= 0:
            return
        
        alpha = max(0, int((self.lifetime / self.max_lifetime) * 255))
        
        # Render text
        text_surf = self.font.render(self.text, True, self.color)
        text_surf_alpha = text_surf.copy()
        text_surf_alpha.set_alpha(alpha)
        
        rect = text_surf_alpha.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(text_surf_alpha, rect)


class FloatingTextManager:
    """Handles multiple active floating text effects."""
    def __init__(self):
        self.popups = []

    def add_popup(self, x, y, text, color, font):
        """Creates a new floating text element."""
        self.popups.append(FloatingText(x, y, text, color, font))

    def update(self):
        """Updates active elements and prunes expired ones."""
        for popup in self.popups:
            popup.update()
        self.popups = [p for p in self.popups if p.lifetime > 0]

    def draw(self, surface):
        """Renders all popups."""
        for popup in self.popups:
            popup.draw(surface)

    def clear(self):
        """Clears all active popups."""
        self.popups.clear()
