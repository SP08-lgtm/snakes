import math
import random
import pygame

class Particle:
    """
    Represents a single visual particle in a burst effect.
    Simulates simple kinematics (velocity, gravity, drag) and alpha-fade out.
    """
    def __init__(self, x, y, color, size=None, speed_range=None, gravity=0.15, drag=0.96):
        self.x = float(x)
        self.y = float(y)
        
        # Coerce color into pygame.Color
        if isinstance(color, (list, tuple)):
            self.color = pygame.Color(*color[:3])
        else:
            self.color = pygame.Color(color)
            
        self.size = size if size is not None else random.randint(3, 7)
        
        # Calculate randomized velocity vectors
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(*(speed_range or (1.0, 4.5)))
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
        self.gravity = gravity
        self.drag = drag
        self.alpha = 255
        self.lifetime = random.randint(15, 35)  # Frame lifetime
        self.max_lifetime = self.lifetime

    def update(self):
        """Updates particle position, velocity, and lifetime."""
        self.vy += self.gravity
        self.vx *= self.drag
        self.vy *= self.drag
        self.x += self.vx
        self.y += self.vy
        
        self.lifetime -= 1
        # Calculate fade ratio
        self.alpha = max(0, int((self.lifetime / self.max_lifetime) * 255))

    def draw(self, surface):
        """Renders the particle with transparency on the target surface."""
        if self.alpha <= 0 or self.size <= 0:
            return
            
        # Draw using a temporary transparent surface for cross-platform alpha support
        s_size = int(self.size * 2)
        if s_size < 1:
            s_size = 1
            
        # Build circular surface with alpha channel
        particle_surf = pygame.Surface((s_size, s_size), pygame.SRCALPHA)
        color_with_alpha = (self.color.r, self.color.g, self.color.b, self.alpha)
        pygame.draw.circle(particle_surf, color_with_alpha, (self.size, self.size), self.size)
        
        # Blit onto target surface
        surface.blit(particle_surf, (int(self.x - self.size), int(self.y - self.size)))


class ParticleSystem:
    """Manages collections of active particles, facilitating burst creation."""
    def __init__(self):
        self.particles = []

    def create_burst(self, x, y, color, count=15, speed_range=(1.5, 5.0), gravity=0.1, drag=0.95, size_range=(3, 7)):
        """Generates a radial burst of particles at (x, y)."""
        for _ in range(count):
            size = random.randint(*size_range)
            p = Particle(x, y, color, size=size, speed_range=speed_range, gravity=gravity, drag=drag)
            self.particles.append(p)

    def update(self):
        """Updates all active particles and prunes dead ones."""
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.lifetime > 0]

    def draw(self, surface):
        """Renders all particles onto the provided surface."""
        for p in self.particles:
            p.draw(surface)

    def clear(self):
        """Clears all active particles from the system."""
        self.particles.clear()
