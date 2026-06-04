import pygame

class Snake:
    """
    Manages the snake's state, growth, movements, collision checks, 
    and advanced visual styling (gradients, tapering, and rotating eyes).
    """
    def __init__(self, start_x, start_y, grid_size):
        self.grid_size = grid_size
        # Initial body coords (head at index 0, followed by tail)
        self.body = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        self.direction = (1, 0)         # Initially moving East (right)
        self.direction_queue = []       # Queued turn actions to prevent self-overlap bugs
        self.grow_pending = 0
        
        # Aesthetic configurations
        self.head_color = pygame.Color(0, 255, 136)   # Bright Neon Green
        self.tail_color = pygame.Color(0, 150, 255)   # Glowing Cyan-Blue

    def change_direction(self, new_dir):
        """Queues a direction change if it does not reverse current or pending movement."""
        # Check against last queued turn, or fallback to current direction
        last_dir = self.direction_queue[-1] if self.direction_queue else self.direction
        
        # Disallow reversing directly
        if (new_dir[0] * -1, new_dir[1] * -1) != last_dir:
            # Avoid queuing duplicate sequential directions
            if not self.direction_queue or self.direction_queue[-1] != new_dir:
                self.direction_queue.append(new_dir)

    def move(self, wrap_around, grid_width, grid_height):
        """Ticks the snake forward by one grid space, processing queued turns."""
        if self.direction_queue:
            self.direction = self.direction_queue.pop(0)
            
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])
        
        # Border wrap-around calculation
        if wrap_around:
            new_head = (new_head[0] % grid_width, new_head[1] % grid_height)
            
        self.body.insert(0, new_head)
        
        # Grow check
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def grow(self, amount=1):
        """Increases pending segment additions."""
        self.grow_pending += amount

    def check_collision(self, wrap_around, grid_width, grid_height, obstacles=[]):
        """Verifies if the head collided with obstacles, self, or walls."""
        head = self.body[0]
        
        # 1. Wall impact (when wrap-around is disabled)
        if not wrap_around:
            if head[0] < 0 or head[0] >= grid_width or head[1] < 0 or head[1] >= grid_height:
                return True
                
        # 2. Self collision
        if head in self.body[1:]:
            return True
            
        # 3. Static obstacle crash
        if head in obstacles:
            return True
            
        return False

    def draw(self, surface):
        """Draws the snake with glowing head, direction eyes, and color gradients."""
        num_segments = len(self.body)
        
        for idx, segment in enumerate(self.body):
            # Calculate linear color gradient from Head to Tail
            ratio = idx / max(1, num_segments - 1)
            r = int(self.head_color.r + (self.tail_color.r - self.head_color.r) * ratio)
            g = int(self.head_color.g + (self.tail_color.g - self.head_color.g) * ratio)
            b = int(self.head_color.b + (self.tail_color.b - self.head_color.b) * ratio)
            color = (r, g, b)
            
            x = segment[0] * self.grid_size
            y = segment[1] * self.grid_size
            
            if idx == 0:
                # Draw glowing head
                glow_r = self.grid_size + 4
                glow_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (0, 255, 136, 45), (glow_r, glow_r), glow_r)
                surface.blit(glow_surf, (x + self.grid_size // 2 - glow_r, y + self.grid_size // 2 - glow_r))
                
                # Head block
                rect = pygame.Rect(x + 1, y + 1, self.grid_size - 2, self.grid_size - 2)
                pygame.draw.rect(surface, color, rect, border_radius=8)
                
                # Dynamic eyes looking in direction of travel
                dx, dy = self.direction
                sz = self.grid_size
                
                if dx == 1:     # Facing Right
                    eyes = [(sz - 6, 6), (sz - 6, sz - 6)]
                elif dx == -1:   # Facing Left
                    eyes = [(6, 6), (6, sz - 6)]
                elif dy == 1:    # Facing Down
                    eyes = [(6, sz - 6), (sz - 6, sz - 6)]
                else:            # Facing Up
                    eyes = [(6, 6), (sz - 6, 6)]
                    
                for ex, ey in eyes:
                    # White sclera
                    pygame.draw.circle(surface, (255, 255, 255), (x + ex, y + ey), 3.5)
                    # Black pupils offset slightly forward
                    pygame.draw.circle(surface, (0, 0, 0), (x + ex + dx, y + ey + dy), 1.5)
            else:
                # Draw body segments with smooth tapering toward the tail
                shrink = int(4.5 * (idx / num_segments))
                size = max(6, self.grid_size - shrink)
                offset = (self.grid_size - size) // 2
                
                rect = pygame.Rect(x + offset + 1, y + offset + 1, size - 2, size - 2)
                r_rad = max(2, (size - 2) // 3)
                pygame.draw.rect(surface, color, rect, border_radius=r_rad)
