import pygame
import math
import random
from game.constants import *


class Particle:
    def __init__(self, pos, color, vel=None, lifetime=0.6, radius=4):
        self.pos      = pygame.Vector2(pos)
        self.color    = color
        self.lifetime = lifetime
        self.max_life = lifetime
        self.radius   = radius
        if vel:
            self.vel = pygame.Vector2(vel)
        else:
            angle = random.uniform(0, math.tau)
            speed = random.uniform(60, 200)
            self.vel = pygame.Vector2(math.cos(angle)*speed, math.sin(angle)*speed)

    def update(self, dt):
        self.pos      += self.vel * dt
        self.vel      *= 0.92
        self.lifetime -= dt

    def draw(self, surface):
        alpha = max(0, int(255 * (self.lifetime / self.max_life)))
        r     = max(1, int(self.radius * (self.lifetime / self.max_life)))
        surf  = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha), (r, r), r)
        surface.blit(surf, (int(self.pos.x)-r, int(self.pos.y)-r))


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit_explosion(self, pos, color, count=18):
        for _ in range(count):
            self.particles.append(Particle(pos, color, lifetime=random.uniform(0.4, 0.9), radius=random.randint(3, 7)))

    def emit_hit(self, pos, color, count=8):
        for _ in range(count):
            self.particles.append(Particle(pos, color, lifetime=random.uniform(0.2, 0.5), radius=random.randint(2, 5)))

    def update(self, dt):
        self.particles = [p for p in self.particles if p.lifetime > 0]
        for p in self.particles:
            p.update(dt)

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)
