# 🐍 Snake Game — Python Turtle

A classic Snake game built with Python's built-in `turtle` module. No external dependencies required.

## Features

- Smooth grid-based movement with buffered input
- Levelling system — snake speeds up every 5 foods eaten
- Score & high score tracking
- Pause / resume support
- Retro dark-terminal aesthetic
- Game over + restart screen

## Controls

| Key | Action |
|-----|--------|
| `↑ ↓ ← →` or `W A S D` | Move snake |
| `P` | Pause / Resume |
| `Q` | Quit |

## Requirements

- Python 3.x  
- No pip installs — `turtle` is part of the standard library

> **Note for Linux users:** If `turtle` is missing, install the Tk backend:  
> `sudo apt-get install python3-tk`

## Run

```bash
python snake.py
```

## Scoring

| Event | Points |
|-------|--------|
| Eat food | 10 × current level |
| Level up | Every 5 foods eaten |

## Project Structure

```
snake-game/
└── snake.py   # entire game in one file
└── README.md
```

## License

MIT — free to use, modify, and share.
