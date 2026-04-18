import pygame
import math
from game.constants import *


class Bullet:
    def __init__(self, pos, angle, speed, owner="player"):
        self.pos    = pygame.Vector2(pos)
        self.vel    = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
        self.owner  = owner   # "player" or "ai"
        self.radius = BULLET_RADIUS
        self.lifetime = BULLET_LIFETIME
        self.alive  = True
        self.trail  = []

    def update(self, dt):
        if not self.alive:
            return
        self.trail.append(pygame.Vector2(self.pos))
        if len(self.trail) > 6:
            self.trail.pop(0)
        self.pos += self.vel * dt
        self.lifetime -= dt
        # Out of arena
        if (self.pos.x < ARENA_LEFT   or self.pos.x > ARENA_RIGHT or
            self.pos.y < ARENA_TOP    or self.pos.y > ARENA_BOTTOM or
            self.lifetime <= 0):
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        color = BULLET_PLAYER if self.owner == "player" else BULLET_AI
        # Trail
        for i, tp in enumerate(self.trail):
            alpha = int(180 * (i / max(len(self.trail), 1)))
            r = max(1, self.radius - 2)
            ts = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(ts, (*color, alpha), (r, r), r)
            surface.blit(ts, (int(tp.x)-r, int(tp.y)-r))
        px, py = int(self.pos.x), int(self.pos.y)
        pygame.draw.circle(surface, color, (px, py), self.radius)
        pygame.draw.circle(surface, WHITE, (px, py), self.radius, 1)
