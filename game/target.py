import pygame
import math
from game.constants import *


class Target:
    def __init__(self, x, y, priority=1):
        self.pos      = pygame.Vector2(x, y)
        self.radius   = TARGET_RADIUS
        self.health   = TARGET_HEALTH
        self.max_health = TARGET_HEALTH
        self.priority = priority   # 1–3; higher = more important
        self.alive    = True
        self.hit_flash = 0.0       # visual flash timer
        self.pulse    = 0.0        # pulsing animation

    def take_damage(self, amount):
        self.health -= amount
        self.hit_flash = 0.25
        if self.health <= 0:
            self.health = 0
            self.alive  = False

    def update(self, dt):
        self.pulse += dt * 2.5
        if self.hit_flash > 0:
            self.hit_flash -= dt

    def draw(self, surface):
        if not self.alive:
            return
        px, py = int(self.pos.x), int(self.pos.y)

        # Outer glow ring
        glow_r = self.radius + 6 + int(3 * math.sin(self.pulse))
        glow_surf = pygame.Surface((glow_r*2+4, glow_r*2+4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*TARGET_COLOR, 40), (glow_r+2, glow_r+2), glow_r)
        surface.blit(glow_surf, (px - glow_r - 2, py - glow_r - 2))

        # Body
        color = TARGET_HIT if self.hit_flash > 0 else TARGET_COLOR
        pygame.draw.circle(surface, color,  (px, py), self.radius)
        pygame.draw.circle(surface, WHITE,  (px, py), self.radius, 2)

        # Priority star indicator
        font = pygame.font.SysFont("consolas", 12, bold=True)
        lbl  = font.render(f"T{self.priority}", True, BLACK)
        surface.blit(lbl, (px - lbl.get_width()//2, py - lbl.get_height()//2))

        # Health bar above target
        bar_w = self.radius * 2
        ratio = self.health / self.max_health
        bx = px - bar_w // 2
        by = py - self.radius - 10
        pygame.draw.rect(surface, DARK_PANEL,   (bx, by, bar_w, 5))
        hcolor = HEALTH_GREEN if ratio > 0.5 else ORANGE if ratio > 0.25 else HEALTH_RED
        pygame.draw.rect(surface, hcolor, (bx, by, int(bar_w * ratio), 5))
