from pieces import Rook, Knight, Bishop, Queen, King, Pawn, opposite

BACK_RANK = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]


class Board:
    def __init__(self):
        self.Grid = [[None for _ in range(8)] for _ in range(8)]

    def set_starting_position(self):
        """Black starts on rows 0-1 and White on rows 6-7."""
        for col, piece_class in enumerate(BACK_RANK):
            self.Grid[0][col] = piece_class("Black")
            self.Grid[1][col] = Pawn("Black")
            self.Grid[6][col] = Pawn("White")
            self.Grid[7][col] = piece_class("White")

    def get_piece(self, row, col):
        return self.Grid[row][col]

    def find_king(self, color):
        for row in range(8):
            for col in range(8):
                piece = self.Grid[row][col]
                if isinstance(piece, King) and piece.color == color:
                    return (row, col)
        return None

    def is_square_attacked(self, row, col, by_color):
        """True if any piece of by_color attacks (row, col), even if the square is empty."""
        for r in range(8):
            for c in range(8):
                piece = self.Grid[r][c]
                if piece is not None and piece.color == by_color:
                    if (row, col) in piece.attacked_squares(r, c, self.Grid):
                        return True
        return False

    def is_in_check(self, color):
        king_square = self.find_king(color)
        if king_square is None:
            return False
        return self.is_square_attacked(*king_square, opposite(color))

    def print_board(self):
        for row in self.Grid:
            print([str(piece) if piece is not None else None for piece in row])
