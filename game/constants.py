# ─── Screen ───────────────────────────────────────────────
SCREEN_WIDTH  = 1000
SCREEN_HEIGHT = 700
TITLE         = "Guardian Defense – AI vs Human"
FPS           = 60

# ─── Colors ───────────────────────────────────────────────
BLACK        = (0,   0,   0)
WHITE        = (255, 255, 255)
RED          = (220,  50,  50)
GREEN        = (50,  200,  80)
BLUE         = (50,  120, 220)
YELLOW       = (255, 220,   0)
ORANGE       = (255, 140,   0)
PURPLE       = (180,  60, 200)
CYAN         = (0,   200, 220)
DARK_BG      = (15,  20,  35)
DARK_PANEL   = (25,  35,  55)
GRID_COLOR   = (30,  45,  65)
HEALTH_RED   = (200,  40,  40)
HEALTH_GREEN = (40,  200,  80)
TARGET_COLOR = (255, 200,   0)
TARGET_HIT   = (255,  80,  30)
SHIELD_COLOR = (80,  160, 255)
BULLET_PLAYER= (255, 100,  50)
BULLET_AI    = (100, 220, 255)

# ─── Arena ────────────────────────────────────────────────
ARENA_MARGIN  = 60
ARENA_LEFT    = ARENA_MARGIN
ARENA_TOP     = ARENA_MARGIN
ARENA_RIGHT   = SCREEN_WIDTH  - ARENA_MARGIN
ARENA_BOTTOM  = SCREEN_HEIGHT - ARENA_MARGIN

# ─── Player ───────────────────────────────────────────────
PLAYER_SPEED        = 220
PLAYER_RADIUS       = 16
PLAYER_MAX_HEALTH   = 100
PLAYER_BULLET_SPEED = 500
PLAYER_FIRE_RATE    = 0.35   # seconds between shots

# ─── AI Defender ──────────────────────────────────────────
AI_RADIUS           = 16
AI_MAX_HEALTH       = 150
AI_BULLET_SPEED     = 420
AI_FIRE_RATE        = 0.9
AI_DETECTION_RADIUS = 350

# Difficulty multipliers: (speed_mult, reaction_mult, prediction_mult, aggression)
DIFFICULTY = {
    "Easy":   {"speed": 130, "reaction": 0.6, "prediction": 0.3, "range": 250, "fire_rate": 1.4},
    "Medium": {"speed": 190, "reaction": 0.85,"prediction": 0.65,"range": 350, "fire_rate": 1.0},
    "Hard":   {"speed": 270, "reaction": 1.0, "prediction": 1.0, "range": 500, "fire_rate": 0.65},
}

# ─── Targets ──────────────────────────────────────────────
TARGET_RADIUS   = 18
TARGET_HEALTH   = 60
NUM_TARGETS     = 5

# ─── Bullets ──────────────────────────────────────────────
BULLET_RADIUS   = 5
BULLET_LIFETIME = 3.0  # seconds

# ─── Game timing ──────────────────────────────────────────
GAME_DURATION   = 90   # seconds
