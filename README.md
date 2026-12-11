# Shape Sequence Memory Game 🎮

A beginner-friendly **Python + Pygame** memory game.  
Watch a sequence of flashing shapes, then click them in the same order!

---

## 📁 Project Structure

```
Shape_Sequence_Memory_Game/
├── main.py           ← Game source code
├── requirements.txt  ← Python dependencies
├── best_score.json   ← Persisted best score (auto-created)
└── README.md         ← This file
```

---

## 🚀 How to Run (Windows PowerShell)

### 1. Open PowerShell and navigate to the project folder

```powershell
cd "C:\Users\Administrator\Shape_Sequence_Memory_Game"
```

### 2. (Recommended) Create and activate a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> If you get an execution-policy error, run this first:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Run the game

```powershell
python main.py
```

A 900 × 700 game window will open immediately.

---

## 🎯 How to Play

| Step | Action |
|------|--------|
| 1 | Click **START GAME** |
| 2 | Watch the shape(s) flash on screen — memorise the order |
| 3 | Click the shapes in the **same order** they flashed |
| 4 | If correct, the level increases and one more shape is added |
| 5 | Keep going as long as you can! |

---

## 🕹️ Controls

| Button | What it does |
|--------|-------------|
| **START GAME** | Starts a new game (also restarts after Game Over) |
| **REPLAY SEQ** | Replays the current sequence without resetting progress |
| **RESET GAME** | Resets level, score, and sequence back to the beginning |
| **QUIT** | Closes the game window |

---

## 🔷 The Four Shapes

| Shape | Colour |
|-------|--------|
| Circle | Red |
| Square | Blue |
| Triangle | Green |
| Diamond | Yellow |

---

## 📊 Scoring

| Event | Points |
|-------|--------|
| Each correct shape click | +10 |
| Completing the full sequence | +50 bonus |
| Best score is saved to `best_score.json` and loaded on start | ✅ |

---

## ⚙️ Difficulty

The sequence flash speed increases slightly with each level (capped at 2×),
so later levels require quicker memory!

---

## 🛠️ Requirements

- Python 3.8 or higher
- pygame 2.1.0 or higher

---

## 📝 Notes

- `best_score.json` is created automatically on first run if it does not exist.  
- No internet connection or API keys are required.  
- All assets are drawn procedurally — no external image files needed.
