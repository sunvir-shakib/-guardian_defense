"""
AI Defender — Guardian Defense
Implements:
  • Module 1 : Threat Evaluation
  • Module 2 : Player Movement Prediction
  • Module 3 : Finite State Machine  (DEFEND / INTERCEPT / COUNTER-ATTACK / RETREAT)
"""

import pygame
import math
import random
from game.constants import *


# ── FSM States ────────────────────────────────────────────
DEFEND        = "DEFEND"
INTERCEPT     = "INTERCEPT"
COUNTER_ATTACK = "COUNTER-ATTACK"
RETREAT       = "RETREAT"

# Threat-score weights
W1, W2, W3 = 1.8, 1.2, 1.0   # distance, velocity_toward, priority


class AIDefender:
    def __init__(self, x, y, difficulty="Medium"):
        self.pos        = pygame.Vector2(x, y)
        self.radius     = AI_RADIUS
        self.health     = AI_MAX_HEALTH
        self.max_health = AI_MAX_HEALTH
        self.alive      = True
        self.state      = DEFEND
        self.angle      = 0.0

        cfg = DIFFICULTY[difficulty]
        self.speed        = cfg["speed"]
        self.reaction     = cfg["reaction"]   # 0-1 scale; higher = faster reaction
        self.pred_factor  = cfg["prediction"] # how much prediction is used
        self.detect_range = cfg["range"]
        self.fire_rate    = cfg["fire_rate"]

        self.fire_timer   = 0.0
        self.move_target  = pygame.Vector2(x, y)
        self.trail        = []

        # Patrol path for DEFEND state
        self.patrol_index = 0
        self.patrol_timer = 0.0

        # State label flash
        self.state_flash  = 0.0

    # ── Threat Evaluation (Module 1) ──────────────────────
    def compute_threat(self, target, player, player_vel):
        d  = self.pos.distance_to(target.pos)
        dist_score = 1.0 / max(d, 1.0)

        # velocity component toward target
        to_target = (target.pos - player.pos)
        dist_pt   = to_target.length()
        if dist_pt > 0 and player_vel.length() > 0:
            vt = player_vel.dot(to_target.normalize())
            vel_score = max(0, vt) / PLAYER_SPEED
        else:
            vel_score = 0.0

        score = (W1 * dist_score +
                 W2 * vel_score  +
                 W3 * (target.priority / 3.0))
        return score

    # ── Movement Prediction (Module 2) ────────────────────
    def predict_player_pos(self, player, lookahead=0.6):
        """predicted_position = current + velocity * time"""
        t = lookahead * self.pred_factor
        return player.pos + player.vel * t

    # ── FSM Transitions (Module 3) ────────────────────────
    def choose_state(self, player, targets):
        health_ratio = self.health / self.max_health

        if health_ratio < 0.22:
            return RETREAT

        dist_to_player = self.pos.distance_to(player.pos)
        player_is_close = dist_to_player < self.detect_range

        if player_is_close:
            # Find highest-threat target
            threat_scores = []
            for t in targets:
                if t.alive:
                    score = self.compute_threat(t, player, player.vel)
                    threat_scores.append((score, t))

            if threat_scores:
                threat_scores.sort(key=lambda x: x[0], reverse=True)
                top_score, _ = threat_scores[0]
                if top_score > 0.015:
                    return INTERCEPT

            # If player health is low enough, counter-attack
            if health_ratio > 0.5:
                return COUNTER_ATTACK

        return DEFEND

    # ── Main Update ───────────────────────────────────────
    def update(self, dt, player, targets, bullets_list):
        if not self.alive:
            return

        # Re-evaluate state every ~0.25s (reaction time)
        self.patrol_timer += dt
        if self.patrol_timer >= (0.25 / max(self.reaction, 0.1)):
            self.patrol_timer = 0
            new_state = self.choose_state(player, targets)
            if new_state != self.state:
                self.state       = new_state
                self.state_flash = 0.5

        # Execute current state
        if self.state == DEFEND:
            self._do_defend(targets)
        elif self.state == INTERCEPT:
            self._do_intercept(player, targets)
        elif self.state == COUNTER_ATTACK:
            self._do_counter(player)
        elif self.state == RETREAT:
            self._do_retreat(targets)

        # Move toward move_target
        direction = self.move_target - self.pos
        if direction.length() > 4:
            self.pos += direction.normalize() * self.speed * dt

        # Clamp to arena
        self.pos.x = max(ARENA_LEFT  + self.radius, min(ARENA_RIGHT  - self.radius, self.pos.x))
        self.pos.y = max(ARENA_TOP   + self.radius, min(ARENA_BOTTOM - self.radius, self.pos.y))

        # Shoot logic
        if self.fire_timer > 0:
            self.fire_timer -= dt
        else:
            self._try_shoot(player, bullets_list)

        # Trail
        self.trail.append(pygame.Vector2(self.pos))
        if len(self.trail) > 14:
            self.trail.pop(0)

        if self.state_flash > 0:
            self.state_flash -= dt

    # ── State Behaviors ───────────────────────────────────
    def _do_defend(self, targets):
        """Orbit around the center of living targets."""
        live = [t for t in targets if t.alive]
        if not live:
            return
        center = pygame.Vector2(0, 0)
        for t in live:
            center += t.pos
        center /= len(live)
        offset_angle = pygame.time.get_ticks() / 1800.0
        radius = 80
        self.move_target = center + pygame.Vector2(
            math.cos(offset_angle) * radius,
            math.sin(offset_angle) * radius
        )

    def _do_intercept(self, player, targets):
        """Move to block the player's predicted path toward the highest-threat target."""
        live = [t for t in targets if t.alive]
        if not live:
            return
        # Highest threat
        best_t = max(live, key=lambda t: self.compute_threat(t, player, player.vel))
        pred   = self.predict_player_pos(player)
        # Position ourselves between predicted player pos and the target
        mid = (pred + best_t.pos) / 2
        self.move_target = mid
        # Face the player
        d = player.pos - self.pos
        if d.length() > 0:
            self.angle = math.atan2(d.y, d.x)

    def _do_counter(self, player):
        """Aggressively move toward the player."""
        self.move_target = pygame.Vector2(player.pos)
        d = player.pos - self.pos
        if d.length() > 0:
            self.angle = math.atan2(d.y, d.x)

    def _do_retreat(self, targets):
        """Find the safest corner away from all targets."""
        corners = [
            pygame.Vector2(ARENA_LEFT  + 60, ARENA_TOP    + 60),
            pygame.Vector2(ARENA_RIGHT - 60, ARENA_TOP    + 60),
            pygame.Vector2(ARENA_LEFT  + 60, ARENA_BOTTOM - 60),
            pygame.Vector2(ARENA_RIGHT - 60, ARENA_BOTTOM - 60),
        ]
        live_pos = [t.pos for t in targets if t.alive]
        best_corner = max(corners, key=lambda c: sum(c.distance_to(p) for p in live_pos) if live_pos else 0)
        self.move_target = best_corner

    def _try_shoot(self, player, bullets_list):
        """Shoot at predicted player position."""
        pred   = self.predict_player_pos(player, lookahead=0.5)
        d      = pred - self.pos
        dist   = d.length()
        if dist < self.detect_range * 1.1 and dist > 0:
            self.angle     = math.atan2(d.y, d.x)
            self.fire_timer = self.fire_rate
            from game.bullet import Bullet
            bullets_list.append(Bullet(
                pygame.Vector2(self.pos),
                self.angle,
                AI_BULLET_SPEED,
                owner="ai"
            ))

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.alive  = False

    # ── Drawing ───────────────────────────────────────────
    def draw(self, surface):
        if not self.alive:
            return
        px, py = int(self.pos.x), int(self.pos.y)

        # Trail
        for i, tp in enumerate(self.trail):
            alpha = int(150 * (i / len(self.trail)))
            r = max(2, int(self.radius * 0.55 * (i / len(self.trail))))
            ts = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(ts, (*BLUE, alpha), (r, r), r)
            surface.blit(ts, (int(tp.x)-r, int(tp.y)-r))

        # Body glow
        glow = pygame.Surface((self.radius*4, self.radius*4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*BLUE, 35), (self.radius*2, self.radius*2), self.radius*2)
        surface.blit(glow, (px - self.radius*2, py - self.radius*2))

        # Body
        state_colors = {DEFEND: BLUE, INTERCEPT: CYAN, COUNTER_ATTACK: ORANGE, RETREAT: PURPLE}
        color = state_colors.get(self.state, BLUE)
        if self.state_flash > 0:
            color = WHITE
        pygame.draw.circle(surface, color, (px, py), self.radius)
        pygame.draw.circle(surface, WHITE, (px, py), self.radius, 2)

        # Gun barrel
        bx = px + int(math.cos(self.angle) * (self.radius + 8))
        by = py + int(math.sin(self.angle) * (self.radius + 8))
        pygame.draw.line(surface, WHITE, (px, py), (bx, by), 3)

        # State label
        font = pygame.font.SysFont("consolas", 10, bold=True)
        slbl = font.render(self.state, True, color)
        surface.blit(slbl, (px - slbl.get_width()//2, py - self.radius - 18))
        namelbl = font.render("AI", True, WHITE)
        surface.blit(namelbl, (px - namelbl.get_width()//2, py - self.radius - 30))

    def draw_hud(self, surface, x, y):
        bar_w = 160
        ratio = self.health / self.max_health
        pygame.draw.rect(surface, DARK_PANEL, (x, y, bar_w, 14), border_radius=4)
        color = HEALTH_GREEN if ratio > 0.5 else ORANGE if ratio > 0.25 else HEALTH_RED
        pygame.draw.rect(surface, color, (x, y, int(bar_w * ratio), 14), border_radius=4)
        pygame.draw.rect(surface, WHITE, (x, y, bar_w, 14), 1, border_radius=4)
