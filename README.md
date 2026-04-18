# 🛡️ Guardian Defense
### AI vs Human — Target Protection Game
**Premier University | Department of CSE | AI Laboratory | 5th Semester**

---

## 📁 Project Structure

```
GuardianDefense/
│
├── main.py                  ← Entry point — run this!
├── requirements.txt         ← Python dependencies
├── README.md                ← This file
│
└── game/
    ├── __init__.py
    ├── constants.py         ← All game settings & tuning values
    ├── game_manager.py      ← Main loop: MENU → PLAYING → GAME_OVER
    ├── player.py            ← Human-controlled attacker
    ├── ai_defender.py       ← AI Agent (FSM + Threat Eval + Prediction)
    ├── target.py            ← Stationary targets the AI protects
    ├── bullet.py            ← Projectile physics
    └── particles.py         ← Visual explosion/hit effects
```

---

## ⚙️ STEP-BY-STEP SETUP IN VS CODE

### STEP 1 — Install Python
1. Go to https://www.python.org/downloads/
2. Download **Python 3.11** or later
3. During installation → ✅ **Check "Add Python to PATH"**
4. Click "Install Now"
5. Verify: open a terminal and type:
   ```
   python --version
   ```

---

### STEP 2 — Install VS Code (if not installed)
1. Go to https://code.visualstudio.com/
2. Download and install for Windows/Mac/Linux

---

### STEP 3 — Open the Project in VS Code
1. Extract the ZIP file to any folder (e.g. `Desktop/GuardianDefense`)
2. Open VS Code
3. Click **File → Open Folder**
4. Select the `GuardianDefense` folder
5. You will see all files in the Explorer panel on the left

---

### STEP 4 — Open a Terminal in VS Code
- Press **Ctrl + `** (backtick key, top-left of keyboard)
- OR go to **Terminal → New Terminal**

---

### STEP 5 — Install Dependencies
In the VS Code terminal, type:

```bash
pip install -r requirements.txt
```

This installs:
- **pygame** — game window, graphics, input
- **numpy** — math for AI calculations

> If `pip` is not found, try: `python -m pip install -r requirements.txt`

---

### STEP 6 — Run the Game
In the VS Code terminal:

```bash
python main.py
```

The game window will open! 🎮

---

## 🎮 HOW TO PLAY

| Action         | Control                    |
|----------------|----------------------------|
| Move Player    | W A S D  or  Arrow Keys    |
| Shoot          | Left Mouse Click           |
| Aim Direction  | Move your Mouse            |
| Restart        | Press R (on Game Over screen) |

### Objective
- **YOU (Red circle)** = Attacker — destroy all 5 yellow targets
- **AI (Blue circle)** = Defender — protect the targets and eliminate you

### Win Conditions
| Winner | Condition |
|--------|-----------|
| Player | Destroy ALL targets before time runs out |
| Player | Defeat the AI Defender |
| AI     | Your health reaches 0 |
| AI     | Timer expires with targets still alive |

---

## 🤖 AI SYSTEM EXPLAINED

### Module 1 — Threat Evaluation
```
Threat Score = w1 × (1/distance) + w2 × velocity_toward_target + w3 × target_priority
```
The AI continuously scores every target to find the most endangered one.

### Module 2 — Movement Prediction
```
predicted_position = current_position + velocity × time
```
The AI doesn't shoot where you ARE — it shoots where you WILL BE.

### Module 3 — Finite State Machine (FSM)
| State          | Behavior                                           |
|----------------|----------------------------------------------------|
| DEFEND         | Orbits around the center of all living targets     |
| INTERCEPT      | Rushes to block the AI's predicted threat path     |
| COUNTER-ATTACK | Aggressively chases and shoots at the player       |
| RETREAT        | Withdraws to a safe corner when health is critical |

---

## 🔧 DIFFICULTY LEVELS

| Setting    | AI Speed | Prediction | Detection Range | Fire Rate |
|------------|----------|------------|-----------------|-----------|
| Easy       | 130      | 30%        | 250 px          | Slow      |
| Medium     | 190      | 65%        | 350 px          | Normal    |
| Hard       | 270      | 100%       | 500 px          | Fast      |

---

## 🛠️ CUSTOMIZATION (Edit `game/constants.py`)

| Variable          | What It Changes                    |
|-------------------|------------------------------------|
| `GAME_DURATION`   | Match length in seconds (default 90)|
| `NUM_TARGETS`     | Number of targets (default 5)      |
| `PLAYER_SPEED`    | How fast you move                  |
| `DIFFICULTY`      | All AI tuning per difficulty level |
| `TARGET_HEALTH`   | How many hits a target can take    |

---

## ❗ TROUBLESHOOTING

| Problem                        | Solution                                            |
|--------------------------------|-----------------------------------------------------|
| `ModuleNotFoundError: pygame`  | Run: `pip install pygame`                           |
| `python not found`             | Make sure Python is added to PATH during install    |
| Window opens and closes fast   | Run from terminal, not by double-clicking           |
| Game runs slow                 | Close other apps; reduce `NUM_TARGETS` in constants |
| Black screen / no graphics     | Update your graphics drivers                        |

---

## 📊 EVALUATION METRICS (for project report)

Track these during testing:
- **Win / Loss Rate** — who wins most often per difficulty
- **Target Survival Time** — how long each target lasts
- **AI Reaction Time** — frames between threat appearing and AI moving
- **Player Feedback** — ask 10 classmates to rate difficulty, fairness, fun (1–5)

---

## 👥 Team

| Name                    | Student ID           |
|-------------------------|----------------------|
| Md. Shaiful Islam Shakib| 022232005101115       |
| Md. Fahim Chowdury      | 0222420005101232      |

**Instructor:** Asif Mohammad Saad, Lecturer, Premier University

---

*Submitted: 1 March 2026 | AI Laboratory — 5th Semester Section C*
