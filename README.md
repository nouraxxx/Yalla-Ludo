# 🎲 Yalla Ludo — Beat the Bot (Python + Tkinter)

A colourful **Ludo game you play against the computer**, built with nothing but the Python standard library. **No `pip install`, no dependencies** — if you have Python, you can play.

<!-- Add a screenshot or GIF: ![screenshot](docs/screenshot.png) -->

## ✨ Features

- **2 pages**: an animated menu (setup) and the game board
- **1, 2 or 3 bots** (you are Red)
- **2 bot brains**: *Chill* (random) and *Sneaky* (prefers captures, safe squares, leaving home, finishing)
- **Sound effects** synthesized in code (dice rattle, steps, captures, sixes, win/lose) with an on/off toggle
- Smooth token animation, glowing movable tokens, winner screen with confetti
- Game logic is separated from the graphics

## 🚀 Run it

```bash
python main.py
```

Requires Python 3.8+ (Tkinter comes with the standard Windows/macOS installers).
On Linux you may need: `sudo apt install python3-tk`.

> Sound uses `winsound` on Windows (built in). On macOS/Linux it uses `afplay` / `aplay` if available, otherwise the game is silent.

## 🕹️ How to play

| Action | Control |
|---|---|
| Roll the dice | Click **ROLL** or press **Space** |
| Move a token | Click a glowing token |
| Back to menu | **Esc** or the *Menu* button |

Rules:
1. Roll a **6** to bring a token out of the house.
2. Land on an opponent to send them home — unless they stand on a ★ or a start square.
3. A **6**, a **capture**, or **reaching the finish** gives another roll. **Three 6s** in a row lose the turn.
4. First to bring all **4 tokens** home wins.

## 📁 Project structure

```
Yalla-Ludo-Tk/
├── main.py     # Tkinter app: menu page, game page, drawing, input
├── logic.py    # rules, board paths, captures, bot AI (no graphics)
├── sounds.py   # sound effects synthesized with the standard library
└── README.md
```

## 🧠 How it works

- Each token stores one `progress` value: `-1` home, `0–50` main track, `51–55` home lane, `56` finished.
- A whole turn (roll → choose → animate → capture → extra turn) is one **generator** driven by Tkinter's `after()` loop, so the window never freezes.
- Bots score every legal move and play the best one.

## 📜 License

MIT — a ⭐ is always appreciated.
