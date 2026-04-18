"""
GameManager — controls all game states:
  MENU  →  PLAYING  →  GAME_OVER
"""

import pygame
import math
import random
from game.constants import *
from game.player      import Player
from game.target      import Target
from game.ai_defender import AIDefender
from game.bullet      import Bullet
from game.particles   import ParticleSystem


STATE_MENU     = "MENU"
STATE_PLAYING  = "PLAYING"
STATE_GAME_OVER= "GAME_OVER"


class GameManager:
    def __init__(self, screen):
        self.screen     = screen
        self.state      = STATE_MENU
        self.difficulty = "Medium"
        self.font_big   = pygame.font.SysFont("consolas", 48, bold=True)
        self.font_med   = pygame.font.SysFont("consolas", 26, bold=True)
        self.font_sml   = pygame.font.SysFont("consolas", 16)
        self.font_tiny  = pygame.font.SysFont("consolas", 13)
        self.particles  = ParticleSystem()

        # Menu button rects
        self._build_menu()

        # Stats for game over screen
        self.result_msg = ""
        self.stats      = {}

    # ── Menu Setup ────────────────────────────────────────
    def _build_menu(self):
        cx = SCREEN_WIDTH  // 2
        self.diff_buttons = {
            "Easy":   pygame.Rect(cx-220, 310, 120, 44),
            "Medium": pygame.Rect(cx- 60, 310, 120, 44),
            "Hard":   pygame.Rect(cx+100, 310, 120, 44),
        }
        self.start_btn = pygame.Rect(cx-100, 400, 200, 54)

    # ── Game Initialisation ───────────────────────────────
    def _start_game(self):
        self.state = STATE_PLAYING
        # Player spawns left-center
        self.player = Player(ARENA_LEFT + 80, (ARENA_TOP + ARENA_BOTTOM)//2)
        # AI spawns right side
        self.ai = AIDefender(ARENA_RIGHT - 80, (ARENA_TOP + ARENA_BOTTOM)//2, self.difficulty)
        # Targets spread across arena (avoid edges and spawns)
        self.targets = self._place_targets()
        self.bullets : list[Bullet] = []
        self.particles = ParticleSystem()
        self.game_time  = GAME_DURATION
        self.score_player = 0
        self.score_ai     = 0
        self.elapsed      = 0.0
        # Track reaction time (first event)
        self.first_threat_detected = False
        self.ai_reaction_start     = None
        self.ai_reaction_time      = None

    def _place_targets(self):
        targets = []
        positions = [
            (SCREEN_WIDTH//2,           SCREEN_HEIGHT//2),
            (SCREEN_WIDTH//2 - 150,     SCREEN_HEIGHT//2 - 130),
            (SCREEN_WIDTH//2 + 150,     SCREEN_HEIGHT//2 - 130),
            (SCREEN_WIDTH//2 - 150,     SCREEN_HEIGHT//2 + 130),
            (SCREEN_WIDTH//2 + 150,     SCREEN_HEIGHT//2 + 130),
        ]
        for i, (x, y) in enumerate(positions[:NUM_TARGETS]):
            targets.append(Target(x, y, priority=i+1))
        return targets

    # ── Event Handling ────────────────────────────────────
    def handle_event(self, event):
        if self.state == STATE_MENU:
            if event.type == pygame.MOUSEBUTTONDOWN:
                for diff, rect in self.diff_buttons.items():
                    if rect.collidepoint(event.pos):
                        self.difficulty = diff
                if self.start_btn.collidepoint(event.pos):
                    self._start_game()

        elif self.state == STATE_PLAYING:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.player.try_shoot(self.bullets)

        elif self.state == STATE_GAME_OVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.state = STATE_MENU

    # ── Update ────────────────────────────────────────────
    def update(self, dt):
        self.particles.update(dt)

        if self.state == STATE_PLAYING:
            self._update_game(dt)

    def _update_game(self, dt):
        self.elapsed    += dt
        self.game_time  -= dt

        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.player.update(dt)
        self.ai.update(dt, self.player, self.targets, self.bullets)

        for t in self.targets:
            t.update(dt)

        for b in self.bullets:
            b.update(dt)
        self.bullets = [b for b in self.bullets if b.alive]

        # ── Collision: player bullets → AI
        for b in self.bullets[:]:
            if b.owner == "player" and b.alive:
                if b.pos.distance_to(self.ai.pos) < self.ai.radius + b.radius:
                    self.ai.take_damage(12)
                    b.alive = False
                    self.particles.emit_hit(b.pos, BLUE)

        # ── Collision: player bullets → targets
        for b in self.bullets[:]:
            if b.owner == "player" and b.alive:
                for t in self.targets:
                    if t.alive and b.pos.distance_to(t.pos) < t.radius + b.radius:
                        t.take_damage(20)
                        b.alive = False
                        self.particles.emit_hit(b.pos, TARGET_COLOR)
                        if not t.alive:
                            self.particles.emit_explosion(t.pos, TARGET_COLOR)

        # ── Collision: AI bullets → player
        for b in self.bullets[:]:
            if b.owner == "ai" and b.alive:
                if b.pos.distance_to(self.player.pos) < self.player.radius + b.radius:
                    self.player.take_damage(10)
                    b.alive = False
                    self.particles.emit_hit(b.pos, RED)

        # ── Check win conditions ───────────────────────────
        targets_alive = [t for t in self.targets if t.alive]
        all_destroyed = len(targets_alive) == 0

        if all_destroyed:
            self._end_game("PLAYER WINS! All targets destroyed!")
        elif not self.player.alive:
            self._end_game("AI WINS! You were eliminated!")
        elif not self.ai.alive:
            self._end_game("PLAYER WINS! AI Defender defeated!")
        elif self.game_time <= 0:
            if targets_alive:
                self._end_game("AI WINS! Time expired — targets protected!")
            else:
                self._end_game("DRAW!")

    def _end_game(self, msg):
        self.result_msg = msg
        alive_count     = len([t for t in self.targets if t.alive])
        self.stats = {
            "Targets Remaining":    f"{alive_count} / {NUM_TARGETS}",
            "Time Survived":        f"{self.elapsed:.1f}s",
            "Difficulty":           self.difficulty,
            "AI Final State":       self.ai.state,
            "Player Health Left":   f"{max(0,self.player.health)} / {PLAYER_MAX_HEALTH}",
        }
        self.state = STATE_GAME_OVER

    # ── Drawing ───────────────────────────────────────────
    def draw(self):
        self.screen.fill(DARK_BG)
        if self.state == STATE_MENU:
            self._draw_menu()
        elif self.state == STATE_PLAYING:
            self._draw_game()
        elif self.state == STATE_GAME_OVER:
            self._draw_game_over()

    def _draw_menu(self):
        # Grid background
        self._draw_grid()
        # Title
        t1 = self.font_big.render("GUARDIAN DEFENSE", True, CYAN)
        t2 = self.font_med.render("AI  vs  Human  —  Target Protection Game", True, WHITE)
        t3 = self.font_sml.render("Premier University · AI Laboratory · 5th Semester", True, YELLOW)
        cx = SCREEN_WIDTH // 2
        self.screen.blit(t1, (cx - t1.get_width()//2, 130))
        self.screen.blit(t2, (cx - t2.get_width()//2, 200))
        self.screen.blit(t3, (cx - t3.get_width()//2, 248))

        # Difficulty label
        dlbl = self.font_sml.render("Select Difficulty:", True, WHITE)
        self.screen.blit(dlbl, (cx - dlbl.get_width()//2, 275))

        diff_colors = {"Easy": GREEN, "Medium": YELLOW, "Hard": RED}
        for diff, rect in self.diff_buttons.items():
            selected = self.difficulty == diff
            color    = diff_colors[diff]
            pygame.draw.rect(self.screen, color if selected else DARK_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, color, rect, 2, border_radius=8)
            lbl = self.font_sml.render(diff, True, BLACK if selected else WHITE)
            self.screen.blit(lbl, (rect.centerx - lbl.get_width()//2, rect.centery - lbl.get_height()//2))

        # Start button
        pygame.draw.rect(self.screen, CYAN, self.start_btn, border_radius=10)
        slbl = self.font_med.render("START GAME", True, BLACK)
        self.screen.blit(slbl, (self.start_btn.centerx - slbl.get_width()//2,
                                self.start_btn.centery - slbl.get_height()//2))

        # Controls hint
        hints = [
            "WASD / Arrow Keys — Move Player",
            "Left Click         — Shoot toward cursor",
            "R (Game Over)      — Return to Menu",
        ]
        for i, h in enumerate(hints):
            hl = self.font_tiny.render(h, True, GRID_COLOR)
            self.screen.blit(hl, (cx - hl.get_width()//2, 490 + i*22))

    def _draw_game(self):
        self._draw_grid()
        self._draw_arena()

        # Draw targets
        for t in self.targets:
            t.draw(self.screen)

        # Bullets
        for b in self.bullets:
            b.draw(self.screen)

        # Particles
        self.particles.draw(self.screen)

        # Entities
        self.player.draw(self.screen)
        self.ai.draw(self.screen)

        # HUD
        self._draw_hud()

    def _draw_arena(self):
        pygame.draw.rect(self.screen, DARK_PANEL,
                         (ARENA_LEFT, ARENA_TOP,
                          ARENA_RIGHT-ARENA_LEFT, ARENA_BOTTOM-ARENA_TOP),
                         border_radius=6)
        pygame.draw.rect(self.screen, GRID_COLOR,
                         (ARENA_LEFT, ARENA_TOP,
                          ARENA_RIGHT-ARENA_LEFT, ARENA_BOTTOM-ARENA_TOP),
                         2, border_radius=6)

    def _draw_hud(self):
        # ── Top bar ───────────────────────────────────────
        pygame.draw.rect(self.screen, DARK_PANEL, (0, 0, SCREEN_WIDTH, ARENA_TOP-2))

        # Player health
        pl = self.font_tiny.render("PLAYER HP", True, RED)
        self.screen.blit(pl, (20, 10))
        self.player.draw_hud(self.screen, 20, 26)

        # AI health
        al = self.font_tiny.render("AI DEFENDER HP", True, BLUE)
        self.screen.blit(al, (SCREEN_WIDTH-185, 10))
        self.ai.draw_hud(self.screen, SCREEN_WIDTH-185, 26)

        # Timer
        time_left = max(0, self.game_time)
        color      = RED if time_left < 15 else YELLOW if time_left < 30 else WHITE
        t_str      = f"TIME: {int(time_left):02d}s"
        tlbl       = self.font_med.render(t_str, True, color)
        self.screen.blit(tlbl, (SCREEN_WIDTH//2 - tlbl.get_width()//2, 12))

        # Targets remaining
        alive = len([t for t in self.targets if t.alive])
        tgt_lbl = self.font_tiny.render(f"Targets: {alive}/{NUM_TARGETS}", True, TARGET_COLOR)
        self.screen.blit(tgt_lbl, (SCREEN_WIDTH//2 - tgt_lbl.get_width()//2, 40))

        # AI State indicator
        state_lbl = self.font_tiny.render(f"AI: {self.ai.state}", True, CYAN)
        self.screen.blit(state_lbl, (SCREEN_WIDTH//2 - state_lbl.get_width()//2, 2))

        # Difficulty badge
        dbadge = self.font_tiny.render(f"[{self.difficulty}]", True, YELLOW)
        self.screen.blit(dbadge, (SCREEN_WIDTH-75, 2))

        # ── Bottom bar ────────────────────────────────────
        by = ARENA_BOTTOM + 4
        ctrl = self.font_tiny.render("WASD/Arrows: Move   |   Left Click: Shoot", True, GRID_COLOR)
        self.screen.blit(ctrl, (SCREEN_WIDTH//2 - ctrl.get_width()//2, by + 8))

    def _draw_game_over(self):
        self._draw_grid()
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        cx = SCREEN_WIDTH // 2

        # Result
        won_player = "PLAYER WINS" in self.result_msg
        color      = GREEN if won_player else BLUE
        res_lbl    = self.font_big.render(self.result_msg, True, color)
        if res_lbl.get_width() > SCREEN_WIDTH - 40:
            res_lbl = self.font_med.render(self.result_msg, True, color)
        self.screen.blit(res_lbl, (cx - res_lbl.get_width()//2, 160))

        # Stats panel
        panel = pygame.Rect(cx-220, 240, 440, 240)
        pygame.draw.rect(self.screen, DARK_PANEL, panel, border_radius=10)
        pygame.draw.rect(self.screen, CYAN,       panel, 2, border_radius=10)

        for i, (k, v) in enumerate(self.stats.items()):
            key_lbl = self.font_sml.render(k + ":", True, CYAN)
            val_lbl = self.font_sml.render(str(v),  True, WHITE)
            y       = 260 + i * 36
            self.screen.blit(key_lbl, (panel.x + 16, y))
            self.screen.blit(val_lbl, (panel.right - val_lbl.get_width() - 16, y))

        # Restart hint
        rlbl = self.font_sml.render("Press  R  to return to Menu", True, YELLOW)
        self.screen.blit(rlbl, (cx - rlbl.get_width()//2, 510))

    def _draw_grid(self):
        step = 50
        for x in range(0, SCREEN_WIDTH, step):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, step):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (SCREEN_WIDTH, y), 1)
