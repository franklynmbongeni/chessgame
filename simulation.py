"""Plays a few scripted moves and prints the board after each one, without the GUI."""
from game import Game

MOVES = [
    ("White pawn d2-d4", (6, 3, 4, 3)),
    ("Black pawn d7-d5", (1, 3, 3, 3)),
]


def run_simulation():
    game = Game()
    print("Initial board:")
    game.board.print_board()

    for description, move in MOVES:
        played = game.attempt_move(*move)
        print(f"\n--- {description}: {'played' if played else 'ILLEGAL'} ---")
        game.board.print_board()
        print(f"Current turn: {game.current_turn}")


if __name__ == "__main__":
    run_simulation()
