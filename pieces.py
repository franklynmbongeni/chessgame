ROOK_DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
BISHOP_DIRECTIONS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
KNIGHT_JUMPS = [(-2, -1), (-2, 1), (2, -1), (2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2)]
KING_STEPS = ROOK_DIRECTIONS + BISHOP_DIRECTIONS


def opposite(color):
    return "Black" if color == "White" else "White"


def on_board(row, col):
    return 0 <= row <= 7 and 0 <= col <= 7


class Piece:
    def __init__(self, piece_type, color):
        self.type = piece_type
        self.color = color
        self.has_moved = False  # needed for the pawn's double step and for castling

    def __str__(self):
        return f"{self.color} {self.type}"

    def attacked_squares(self, row, col, board):
        # for every piece except the pawn, the squares it attacks are the squares it can move to
        return self.valid_moves(row, col, board)

    def _slide(self, row, col, board, directions):
        # keep going in each direction until the edge, a friendly piece (stop before it)
        # or an enemy piece (capture it, then stop)
        moves = []
        for row_step, col_step in directions:
            new_row, new_col = row + row_step, col + col_step
            while on_board(new_row, new_col):
                target = board[new_row][new_col]
                if target is None:
                    moves.append((new_row, new_col))
                else:
                    if target.color != self.color:
                        moves.append((new_row, new_col))
                    break
                new_row += row_step
                new_col += col_step
        return moves

    def _step(self, row, col, board, offsets):
        # a single jump to each offset, onto an empty square or an enemy piece
        moves = []
        for row_offset, col_offset in offsets:
            new_row, new_col = row + row_offset, col + col_offset
            if on_board(new_row, new_col):
                target = board[new_row][new_col]
                if target is None or target.color != self.color:
                    moves.append((new_row, new_col))
        return moves


class Pawn(Piece):
    def __init__(self, color):
        super().__init__("Pawn", color)

    def direction(self):
        return -1 if self.color == "White" else 1

    def valid_moves(self, row, col, board):
        moves = []
        new_row = row + self.direction()

        # one square straight ahead, and two from the starting square
        if on_board(new_row, col) and board[new_row][col] is None:
            moves.append((new_row, col))
            two_ahead = row + 2 * self.direction()
            if not self.has_moved and on_board(two_ahead, col) and board[two_ahead][col] is None:
                moves.append((two_ahead, col))

        # capture diagonally
        for capture_row, capture_col in self.attacked_squares(row, col, board):
            target = board[capture_row][capture_col]
            if target is not None and target.color != self.color:
                moves.append((capture_row, capture_col))

        return moves

    def attacked_squares(self, row, col, board):
        # a pawn attacks both forward diagonals, even when nothing is there to capture
        new_row = row + self.direction()
        return [(new_row, new_col) for new_col in (col - 1, col + 1) if on_board(new_row, new_col)]


class Rook(Piece):
    def __init__(self, color):
        super().__init__("Rook", color)

    def valid_moves(self, row, col, board):
        return self._slide(row, col, board, ROOK_DIRECTIONS)


class Knight(Piece):
    def __init__(self, color):
        super().__init__("Knight", color)

    def valid_moves(self, row, col, board):
        return self._step(row, col, board, KNIGHT_JUMPS)


class Bishop(Piece):
    def __init__(self, color):
        super().__init__("Bishop", color)

    def valid_moves(self, row, col, board):
        return self._slide(row, col, board, BISHOP_DIRECTIONS)


class Queen(Piece):
    def __init__(self, color):
        super().__init__("Queen", color)

    def valid_moves(self, row, col, board):
        # the rook and bishop movement combined
        return self._slide(row, col, board, ROOK_DIRECTIONS + BISHOP_DIRECTIONS)


class King(Piece):
    def __init__(self, color):
        super().__init__("King", color)

    def valid_moves(self, row, col, board):
        # castling is handled in Game, since it needs the rook and the move history
        return self._step(row, col, board, KING_STEPS)
