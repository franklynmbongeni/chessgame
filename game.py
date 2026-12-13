from board import Board
from pieces import Pawn, Rook, Knight, Bishop, Queen, King, opposite

PROMOTIONS = {"Queen": Queen, "Rook": Rook, "Bishop": Bishop, "Knight": Knight}


class Game:
    def __init__(self):
        self.board = Board()
        self.board.set_starting_position()
        self.current_turn = "White"
        self.last_move = None  # (piece, start_row, start_col, end_row, end_col), needed for en passant
        self.promotion_choice = "Queen"  # what a pawn turns into: "Queen", "Rook", "Bishop" or "Knight"
        self.halfmove_clock = 0  # moves since the last capture or pawn move, for the fifty-move rule
        self.position_counts = {}  # how often each position has occurred, for threefold repetition
        self.record_position()

    # ---------------------------------------------------------------- moving

    def attempt_move(self, start_row, start_col, end_row, end_col):
        """Plays the move if it is legal and returns True, otherwise returns False."""
        piece = self.board.get_piece(start_row, start_col)
        if piece is None or piece.color != self.current_turn or self.draw_reason() is not None:
            return False

        grid = self.board.Grid
        destination = (end_row, end_col)

        if destination in self.castling_moves(start_row, start_col):
            # the rook jumps to the other side of the king
            rook_from, rook_to = (7, 5) if end_col == 6 else (0, 3)
            rook = grid[start_row][rook_from]
            grid[start_row][rook_to] = rook
            grid[start_row][rook_from] = None
            rook.has_moved = True
            captured = None
        elif destination in self.en_passant_moves(start_row, start_col):
            # the captured pawn is beside the moving pawn, not on the square it moves to
            captured = grid[start_row][end_col]
            grid[start_row][end_col] = None
        elif self.is_legal_move(start_row, start_col, end_row, end_col):
            captured = grid[end_row][end_col]
        else:
            return False

        grid[end_row][end_col] = piece
        grid[start_row][start_col] = None
        piece.has_moved = True
        self.last_move = (piece, start_row, start_col, end_row, end_col)

        if isinstance(piece, Pawn) and end_row in (0, 7):
            grid[end_row][end_col] = PROMOTIONS[self.promotion_choice](piece.color)

        # fifty-move rule: a capture or pawn move resets the clock
        if captured is not None or isinstance(piece, Pawn):
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        self.current_turn = opposite(self.current_turn)
        self.record_position()
        return True

    def _king_safe_after(self, color, changes):
        """Tries out {(row, col): piece} changes on the board, checks whether
        color's king is safe, then always puts the board back."""
        grid = self.board.Grid
        originals = {(row, col): grid[row][col] for row, col in changes}
        for (row, col), piece in changes.items():
            grid[row][col] = piece
        try:
            return not self.board.is_in_check(color)
        finally:
            for (row, col), piece in originals.items():
                grid[row][col] = piece

    # ----------------------------------------------------------- legal moves

    def is_legal_move(self, start_row, start_col, end_row, end_col):
        """A normal move is legal if the piece can make it and it doesn't leave its own king in check."""
        piece = self.board.get_piece(start_row, start_col)
        if piece is None or (end_row, end_col) not in piece.valid_moves(start_row, start_col, self.board.Grid):
            return False
        return self._king_safe_after(piece.color, {(start_row, start_col): None, (end_row, end_col): piece})

    def legal_moves(self, row, col):
        """Every legal move for the piece on (row, col), including castling and en passant."""
        piece = self.board.get_piece(row, col)
        if piece is None:
            return []
        moves = [
            (end_row, end_col)
            for end_row, end_col in piece.valid_moves(row, col, self.board.Grid)
            if self.is_legal_move(row, col, end_row, end_col)
        ]
        return moves + self.castling_moves(row, col) + self.en_passant_moves(row, col)

    def has_castling_right(self, color, rook_col):
        """The king and that rook are both still unmoved on their home squares."""
        home_row = 7 if color == "White" else 0
        king = self.board.Grid[home_row][4]
        rook = self.board.Grid[home_row][rook_col]
        return (isinstance(king, King) and king.color == color and not king.has_moved
                and isinstance(rook, Rook) and rook.color == color and not rook.has_moved)

    def castling_moves(self, row, col):
        """King destinations for castling. Needs castling rights, empty squares between
        king and rook, and the king may not be in, pass through or land in check."""
        king = self.board.get_piece(row, col)
        if not isinstance(king, King):
            return []
        enemy = opposite(king.color)
        if self.board.is_square_attacked(row, col, enemy):
            return []

        moves = []
        # (rook column, squares that must be empty, squares the king crosses, king destination)
        sides = [
            (7, [5, 6], [5, 6], 6),     # kingside
            (0, [1, 2, 3], [3, 2], 2),  # queenside
        ]
        for rook_col, empty_cols, king_path, king_dest in sides:
            if not self.has_castling_right(king.color, rook_col):
                continue
            if any(self.board.Grid[row][c] is not None for c in empty_cols):
                continue
            if any(self.board.is_square_attacked(row, c, enemy) for c in king_path):
                continue
            moves.append((row, king_dest))
        return moves

    def en_passant_moves(self, row, col):
        """A pawn can capture an enemy pawn that just moved two squares to land
        beside it, but only on the very next move."""
        pawn = self.board.get_piece(row, col)
        if not isinstance(pawn, Pawn) or self.last_move is None:
            return []
        last_piece, last_start_row, _, last_end_row, last_end_col = self.last_move
        if (not isinstance(last_piece, Pawn) or last_piece.color == pawn.color
                or abs(last_start_row - last_end_row) != 2
                or last_end_row != row or abs(last_end_col - col) != 1
                or self.board.Grid[last_end_row][last_end_col] is not last_piece):
            return []

        target = (row + pawn.direction(), last_end_col)
        changes = {(row, col): None, (last_end_row, last_end_col): None, target: pawn}
        return [target] if self._king_safe_after(pawn.color, changes) else []

    # ----------------------------------------------------------- game status

    def has_any_legal_move(self, color):
        for row in range(8):
            for col in range(8):
                piece = self.board.get_piece(row, col)
                if piece is not None and piece.color == color and self.legal_moves(row, col):
                    return True
        return False

    def is_checkmate(self, color):
        return self.board.is_in_check(color) and not self.has_any_legal_move(color)

    def is_stalemate(self, color):
        return not self.board.is_in_check(color) and not self.has_any_legal_move(color)

    def position_key(self):
        """Two positions are the same if the pieces, the side to move,
        castling rights and en passant chances all match."""
        grid = self.board.Grid
        squares = tuple(
            (piece.type, piece.color) if piece is not None else None
            for row in grid for piece in row
        )
        castling = tuple(
            self.has_castling_right(color, rook_col)
            for color in ("White", "Black") for rook_col in (7, 0)
        )
        en_passant = tuple(sorted(
            move
            for row in range(8) for col in range(8)
            if grid[row][col] is not None and grid[row][col].color == self.current_turn
            for move in self.en_passant_moves(row, col)
        ))
        return (squares, self.current_turn, castling, en_passant)

    def record_position(self):
        key = self.position_key()
        self.position_counts[key] = self.position_counts.get(key, 0) + 1

    def is_insufficient_material(self):
        """Neither side can possibly checkmate: K v K, K+B v K, K+N v K,
        or only bishops left, all on the same colour squares."""
        minor_pieces = []
        for row in range(8):
            for col in range(8):
                piece = self.board.Grid[row][col]
                if piece is None or isinstance(piece, King):
                    continue
                if isinstance(piece, (Pawn, Rook, Queen)):
                    return False
                minor_pieces.append((piece, row, col))

        if len(minor_pieces) <= 1:
            return True
        if all(isinstance(piece, Bishop) for piece, _, _ in minor_pieces):
            return len({(row + col) % 2 for _, row, col in minor_pieces}) == 1
        return False

    def draw_reason(self):
        """"fifty_move", "repetition", "insufficient_material" or None."""
        if self.halfmove_clock >= 100:  # 50 moves by each player
            return "fifty_move"
        if self.position_counts.get(self.position_key(), 0) >= 3:
            return "repetition"
        if self.is_insufficient_material():
            return "insufficient_material"
        return None

    def game_status(self):
        """Status for the player to move: "checkmate", "stalemate", "fifty_move",
        "repetition", "insufficient_material", "check" or "ongoing"."""
        in_check = self.board.is_in_check(self.current_turn)
        if not self.has_any_legal_move(self.current_turn):
            return "checkmate" if in_check else "stalemate"
        return self.draw_reason() or ("check" if in_check else "ongoing")
