import pygame
import math
from game.constants import *


class Player:
    def __init__(self, x, y):
        self.pos    = pygame.Vector2(x, y)
        self.vel    = pygame.Vector2(0, 0)
        self.radius = PLAYER_RADIUS
        self.health = PLAYER_MAX_HEALTH
        self.max_health = PLAYER_MAX_HEALTH
        self.fire_timer = 0.0
        self.alive  = True
        self.angle  = 0.0          # facing direction (radians)
        self.trail  = []           # position trail for visual effect

    # ── movement ──────────────────────────────────────────
    def handle_input(self, keys):
        self.vel = pygame.Vector2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:    self.vel.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  self.vel.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  self.vel.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.vel.x += 1
        if self.vel.length() > 0:
            self.vel = self.vel.normalize() * PLAYER_SPEED

    def update(self, dt):
        if not self.alive:
            return
        self.pos += self.vel * dt
        # Clamp to arena
        self.pos.x = max(ARENA_LEFT  + self.radius, min(ARENA_RIGHT  - self.radius, self.pos.x))
        self.pos.y = max(ARENA_TOP   + self.radius, min(ARENA_BOTTOM - self.radius, self.pos.y))
        # Update facing angle toward mouse
        mx, my = pygame.mouse.get_pos()
        dx, dy = mx - self.pos.x, my - self.pos.y
        if dx or dy:
            self.angle = math.atan2(dy, dx)
        # Trail
        self.trail.append(pygame.Vector2(self.pos))
        if len(self.trail) > 12:
            self.trail.pop(0)
        # Fire cooldown
        if self.fire_timer > 0:
            self.fire_timer -= dt

    def try_shoot(self, bullets_list):
        if self.fire_timer <= 0:
            self.fire_timer = PLAYER_FIRE_RATE
            from game.bullet import Bullet
            bullets_list.append(Bullet(
                pygame.Vector2(self.pos),
                self.angle,
                PLAYER_BULLET_SPEED,
                owner="player"
            ))

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.alive  = False

    # ── drawing ───────────────────────────────────────────
    def draw(self, surface):
        if not self.alive:
            return
        # Trail
        for i, tp in enumerate(self.trail):
            alpha = int(180 * (i / len(self.trail)))
            r = max(2, int(self.radius * 0.5 * (i / len(self.trail))))
            trail_surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, (*RED, alpha), (r, r), r)
            surface.blit(trail_surf, (int(tp.x)-r, int(tp.y)-r))

        # Body
        px, py = int(self.pos.x), int(self.pos.y)
        pygame.draw.circle(surface, RED,   (px, py), self.radius)
        pygame.draw.circle(surface, WHITE, (px, py), self.radius, 2)
        # Gun barrel
        bx = px + int(math.cos(self.angle) * (self.radius + 8))
        by = py + int(math.sin(self.angle) * (self.radius + 8))
        pygame.draw.line(surface, WHITE, (px, py), (bx, by), 3)
        # Label
        font = pygame.font.SysFont("consolas", 11)
        lbl = font.render("YOU", True, WHITE)
        surface.blit(lbl, (px - lbl.get_width()//2, py - self.radius - 16))

    def draw_hud(self, surface, x, y):
        bar_w = 160
        ratio = self.health / self.max_health
        pygame.draw.rect(surface, DARK_PANEL, (x, y, bar_w, 14), border_radius=4)
        color = HEALTH_GREEN if ratio > 0.5 else ORANGE if ratio > 0.25 else HEALTH_RED
        pygame.draw.rect(surface, color, (x, y, int(bar_w * ratio), 14), border_radius=4)
        pygame.draw.rect(surface, WHITE, (x, y, bar_w, 14), 1, border_radius=4)
