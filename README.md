 chess game
# ♟️ Python Chess

A chess engine and GUI built from scratch in Python — no external chess libraries, just object-oriented design and pygame for rendering.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![pygame](https://img.shields.io/badge/pygame-2.x-green)
![Tests](https://img.shields.io/badge/tests-pytest-yellow)

## Features

- **Full piece movement logic** — Pawn, Rook, Knight, Bishop, Queen, and King, each implemented as its own class with its own `valid_moves` logic. Sliding pieces share one helper, as do the knight and king.
- **Legal move checking** — moves that would leave your own king in check are rejected, including moves by pinned pieces.
- **Special moves** — castling (with all the rules: unmoved king and rook, empty path, no castling out of, through, or into check), en passant, and pawn promotion.
- **Game end detection** — checkmate and stalemate, plus draws by the fifty-move rule, threefold repetition, and insufficient material.
- **Interactive GUI** — click-to-select, click-to-move board rendered with pygame. The selected piece and its legal moves are highlighted, and clicking another of your pieces switches the selection. The window title shows whose turn it is, check, and the result.
- **Unit tested** — piece movement and all game rules are covered with `pytest`.

## Project structure

```
chess/
├── pieces.py        # Piece base class + Pawn, Rook, Knight, Bishop, Queen, King
├── board.py         # Board state, starting position, attacked squares, is_in_check
├── game.py          # Game rules: legal moves, special moves, checkmate, stalemate, draws
├── gui.py           # pygame GUI — click-to-move interface with highlighting
├── main.py          # entry point: starts the GUI
├── simulation.py    # scripted demo game (no GUI, prints board to console)
├── test_pieces.py   # pytest suite for piece movement rules
├── test_game.py     # pytest suite for game rules
└── README.md
```

## Getting started

### Requirements

```
pip install pygame pytest
```

### Run the GUI

```
python main.py
```

Click a piece to select it (legal moves are highlighted), then click a destination square to move.

### Run the console simulation

```
python simulation.py
```

Prints the board to the terminal after each scripted move — useful for debugging game logic without the GUI.

### Run the tests

```
pytest -v
```

## Roadmap

- [x] Prevent moves that leave your own king in check
- [x] Checkmate / stalemate detection
- [x] Castling
- [x] En passant
- [x] Pawn promotion
- [x] Draw rules (fifty-move, threefold repetition, insufficient material)
- [ ] Choose the promotion piece in the GUI (currently always a queen)
- [ ] Move history / algebraic notation display

## Why I built this

A from-scratch chess engine touches a lot of core CS ground at once: object-oriented design (inheritance and polymorphism across piece types), 2D grid/coordinate logic, game-state management, and eventually more involved rule-checking (check/checkmate) that ties movement, board state, and turn logic together. It's also just a genuinely fun project to debug — the rules are precise enough that bugs are obvious once you see them, but subtle enough to actually make you think.

## License

MIT — do whatever you want with it. 

AUTHOR

Mbongeni Franklyn Ngwenya
