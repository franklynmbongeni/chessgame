import pygame
from game import Game
from pieces import opposite

pygame.init()

SQUARE_SIZE = 100
BOARD_SIZE = SQUARE_SIZE * 8

LIGHT = (235, 210, 183)
DARK = (160, 110, 80)
WHITE_PIECE = (250, 250, 250)
BLACK_PIECE = (20, 20, 20)
SELECTED_COLOR = (246, 246, 105, 160)  # translucent yellow
MOVE_COLOR = (40, 40, 40, 90)          # translucent dark grey

LABELS = {"Pawn": "P", "Rook": "R", "Knight": "N", "Bishop": "B", "Queen": "Q", "King": "K"}

DRAW_CAPTIONS = {
    "stalemate": "Stalemate - draw",
    "fifty_move": "Draw - fifty-move rule",
    "repetition": "Draw - threefold repetition",
    "insufficient_material": "Draw - insufficient material",
}

screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE))
font = pygame.font.SysFont("arial", 42, bold=True)

game = Game()


def square_from_mouse():
    """Converts the mouse position to a (row, col) board square."""
    x, y = pygame.mouse.get_pos()
    return (y // SQUARE_SIZE, x // SQUARE_SIZE)


def square_center(row, col):
    return (col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2)


def caption(status):
    if status == "checkmate":
        return f"Checkmate - {opposite(game.current_turn)} wins"
    if status in DRAW_CAPTIONS:
        return DRAW_CAPTIONS[status]
    if status == "check":
        return f"Chess Turn {game.current_turn} - CHECK"
    return f"Chess Turn {game.current_turn}"


def draw_board():
    for row in range(8):
        for col in range(8):
            color = LIGHT if (row + col) % 2 == 0 else DARK
            rect = pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
            pygame.draw.rect(screen, color, rect)


def draw_highlights(selected_square, moves):
    """Yellow square under the selected piece, a dot on each empty square
    it can move to and a ring around each piece it can capture."""
    if selected_square is None:
        return
    overlay = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)

    row, col = selected_square
    pygame.draw.rect(overlay, SELECTED_COLOR,
                     pygame.Rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    for row, col in moves:
        if game.board.get_piece(row, col) is None:
            pygame.draw.circle(overlay, MOVE_COLOR, square_center(row, col), SQUARE_SIZE // 7)
        else:
            pygame.draw.circle(overlay, MOVE_COLOR, square_center(row, col), SQUARE_SIZE // 2 - 2, width=8)

    screen.blit(overlay, (0, 0))


def draw_pieces():
    for row in range(8):
        for col in range(8):
            piece = game.board.get_piece(row, col)
            if piece is None:
                continue

            center = square_center(row, col)
            fill = WHITE_PIECE if piece.color == "White" else BLACK_PIECE
            pygame.draw.circle(screen, fill, center, SQUARE_SIZE // 2 - 10)

            text_color = BLACK_PIECE if piece.color == "White" else WHITE_PIECE
            text_surface = font.render(LABELS[piece.type], True, text_color)
            screen.blit(text_surface, text_surface.get_rect(center=center))


def main():
    clock = pygame.time.Clock()
    selected_square = None
    highlighted_moves = []
    status = "ongoing"  # recalculated only after a move, not every frame
    pygame.display.set_caption(caption(status))

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                clicked = square_from_mouse()
                piece = game.board.get_piece(*clicked)

                if piece is not None and piece.color == game.current_turn and clicked != selected_square:
                    # select a piece, or switch to another of your own pieces
                    selected_square = clicked
                elif selected_square is not None and game.attempt_move(*selected_square, *clicked):
                    status = game.game_status()
                    pygame.display.set_caption(caption(status))
                    selected_square = None
                else:
                    # clicking the selected piece again, or a square it can't reach, cancels
                    selected_square = None

                # legal moves are only worked out when the selection changes, not every frame
                game_over = status not in ("ongoing", "check")
                if selected_square is None or game_over:
                    highlighted_moves = []
                else:
                    highlighted_moves = game.legal_moves(*selected_square)

        draw_board()
        draw_highlights(selected_square, highlighted_moves)
        draw_pieces()
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
