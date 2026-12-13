from game import Game
from pieces import King, Rook, Pawn, Knight, Queen, Bishop


def empty_game():
    """a game with an empty board, white to move"""
    game = Game()
    game.board.Grid = [[None for _ in range(8)] for _ in range(8)]
    return game


def test_starting_position_knight_has_two_legal_moves():
    game = Game()
    assert sorted(game.legal_moves(7, 1)) == [(5, 0), (5, 2)]


def test_pinned_piece_cannot_leave_the_pin():
    game = empty_game()
    game.board.Grid[7][4] = King("White")
    game.board.Grid[6][4] = Rook("White")   # pinned by the black rook
    game.board.Grid[0][4] = Rook("Black")
    game.board.Grid[0][0] = King("Black")

    assert game.is_legal_move(6, 4, 6, 0) is False  # steps off the file
    assert game.is_legal_move(6, 4, 3, 4) is True   # stays on the file
    assert game.is_legal_move(6, 4, 0, 4) is True   # captures the attacker


def test_king_cannot_move_into_check():
    game = empty_game()
    game.board.Grid[7][4] = King("White")
    game.board.Grid[0][3] = Rook("Black")   # controls the whole d-file
    game.board.Grid[0][7] = King("Black")

    assert game.is_legal_move(7, 4, 7, 3) is False
    assert game.is_legal_move(7, 4, 7, 5) is True


def test_must_get_out_of_check():
    game = empty_game()
    game.board.Grid[7][4] = King("White")
    game.board.Grid[6][0] = Pawn("White")
    game.board.Grid[0][4] = Rook("Black")   # gives check
    game.board.Grid[0][0] = King("Black")

    assert game.legal_moves(6, 0) == []      # pawn move doesn't stop the check
    assert game.attempt_move(6, 0, 5, 0) is False
    assert game.attempt_move(7, 4, 7, 3) is True


def test_rejected_move_leaves_board_and_turn_unchanged():
    game = empty_game()
    king = King("White")
    knight = Knight("White")
    enemy_rook = Rook("Black")
    game.board.Grid[7][4] = king
    game.board.Grid[6][4] = knight          # pinned
    game.board.Grid[0][4] = enemy_rook
    game.board.Grid[0][0] = King("Black")

    assert game.attempt_move(6, 4, 4, 5) is False
    assert game.board.Grid[6][4] is knight
    assert game.board.Grid[4][5] is None
    assert game.board.Grid[0][4] is enemy_rook
    assert game.current_turn == "White"


def test_starting_position_is_ongoing():
    game = Game()
    assert game.game_status() == "ongoing"


def test_check_but_not_mate():
    game = empty_game()
    game.board.Grid[7][4] = King("White")
    game.board.Grid[0][4] = Rook("Black")
    game.board.Grid[0][0] = King("Black")

    assert game.game_status() == "check"
    assert game.is_checkmate("White") is False


def test_fools_mate_is_checkmate():
    game = Game()
    assert game.attempt_move(6, 5, 5, 5)  # f3
    assert game.attempt_move(1, 4, 3, 4)  # e5
    assert game.attempt_move(6, 6, 4, 6)  # g4
    assert game.attempt_move(0, 3, 4, 7)  # Qh4#

    assert game.is_checkmate("White") is True
    assert game.game_status() == "checkmate"


def test_back_rank_checkmate():
    game = empty_game()
    game.board.Grid[7][6] = King("White")
    for col in (5, 6, 7):
        game.board.Grid[6][col] = Pawn("White")
    game.board.Grid[7][0] = Rook("Black")
    game.board.Grid[0][0] = King("Black")

    assert game.is_checkmate("White") is True
    assert game.is_stalemate("White") is False


def test_stalemate():
    game = empty_game()
    game.board.Grid[0][0] = King("Black")   # a8
    game.board.Grid[2][1] = Queen("White")  # b6 covers a7, b7, b8
    game.board.Grid[7][7] = King("White")
    game.current_turn = "Black"

    assert game.is_stalemate("Black") is True
    assert game.is_checkmate("Black") is False
    assert game.game_status() == "stalemate"


def test_legal_move_still_switches_turn():
    game = Game()
    assert game.attempt_move(6, 4, 4, 4) is True
    assert game.current_turn == "Black"


# castling
def castling_game():
    game = empty_game()
    game.board.Grid[7][4] = King("White")
    game.board.Grid[7][0] = Rook("White")
    game.board.Grid[7][7] = Rook("White")
    game.board.Grid[0][4] = King("Black")
    game.board.Grid[0][0] = Rook("Black")
    game.board.Grid[0][7] = Rook("Black")
    return game


def test_white_castles_kingside():
    game = castling_game()
    assert game.attempt_move(7, 4, 7, 6) is True
    assert isinstance(game.board.Grid[7][6], King)
    assert isinstance(game.board.Grid[7][5], Rook)
    assert game.board.Grid[7][4] is None
    assert game.board.Grid[7][7] is None
    assert game.current_turn == "Black"


def test_black_castles_queenside():
    game = castling_game()
    game.current_turn = "Black"
    assert game.attempt_move(0, 4, 0, 2) is True
    assert isinstance(game.board.Grid[0][2], King)
    assert isinstance(game.board.Grid[0][3], Rook)
    assert game.board.Grid[0][0] is None


def test_cannot_castle_with_pieces_in_the_way():
    game = Game()
    assert game.castling_moves(7, 4) == []


def test_cannot_castle_out_of_check():
    game = castling_game()
    game.board.Grid[3][4] = Rook("Black")   # checks the white king
    assert game.castling_moves(7, 4) == []


def test_cannot_castle_through_attacked_square():
    game = castling_game()
    game.board.Grid[3][5] = Rook("Black")   # attacks f1, which the king crosses
    assert (7, 6) not in game.castling_moves(7, 4)
    assert (7, 2) in game.castling_moves(7, 4)   # queenside is still fine


def test_pawn_attack_blocks_castling():
    game = castling_game()
    game.board.Grid[6][6] = Pawn("Black")   # attacks f1 and h1
    assert (7, 6) not in game.castling_moves(7, 4)


def test_cannot_castle_after_king_has_moved():
    game = castling_game()
    assert game.attempt_move(7, 4, 7, 5)    # king steps right
    assert game.attempt_move(0, 4, 0, 5)
    assert game.attempt_move(7, 5, 7, 4)    # and back
    assert game.attempt_move(0, 5, 0, 4)
    assert game.castling_moves(7, 4) == []


def test_cannot_castle_with_moved_rook():
    game = castling_game()
    assert game.attempt_move(7, 7, 6, 7)
    assert game.attempt_move(0, 4, 0, 5)
    assert game.attempt_move(6, 7, 7, 7)
    assert game.attempt_move(0, 5, 0, 4)
    assert game.castling_moves(7, 4) == [(7, 2)]


# en passant
def test_en_passant_capture():
    game = Game()
    assert game.attempt_move(6, 4, 4, 4)  # e4
    assert game.attempt_move(1, 0, 2, 0)  # a6
    assert game.attempt_move(4, 4, 3, 4)  # e5
    assert game.attempt_move(1, 3, 3, 3)  # d5, passing the white pawn
    assert game.attempt_move(3, 4, 2, 3) is True  # exd6 en passant

    assert isinstance(game.board.Grid[2][3], Pawn)
    assert game.board.Grid[2][3].color == "White"
    assert game.board.Grid[3][3] is None   # black pawn was captured
    assert game.board.Grid[3][4] is None


def test_en_passant_only_right_after_the_double_step():
    game = Game()
    assert game.attempt_move(6, 4, 4, 4)  # e4
    assert game.attempt_move(1, 0, 2, 0)  # a6
    assert game.attempt_move(4, 4, 3, 4)  # e5
    assert game.attempt_move(1, 3, 3, 3)  # d5
    assert game.attempt_move(6, 7, 5, 7)  # h3, white waits
    assert game.attempt_move(1, 7, 2, 7)  # h6
    assert game.attempt_move(3, 4, 2, 3) is False


def test_no_en_passant_after_single_steps():
    game = Game()
    assert game.attempt_move(6, 4, 4, 4)  # e4
    assert game.attempt_move(1, 3, 2, 3)  # d6
    assert game.attempt_move(4, 4, 3, 4)  # e5
    assert game.attempt_move(2, 3, 3, 3)  # d5, but in two single steps
    assert game.en_passant_moves(3, 4) == []


# promotion
def promotion_game():
    game = empty_game()
    pawn = Pawn("White")
    pawn.has_moved = True
    game.board.Grid[1][0] = pawn
    game.board.Grid[7][4] = King("White")
    game.board.Grid[2][7] = King("Black")
    return game


def test_pawn_promotes_to_queen_by_default():
    game = promotion_game()
    assert game.attempt_move(1, 0, 0, 0) is True
    promoted = game.board.Grid[0][0]
    assert isinstance(promoted, Queen)
    assert promoted.color == "White"


def test_pawn_promotes_to_chosen_piece():
    game = promotion_game()
    game.promotion_choice = "Knight"
    assert game.attempt_move(1, 0, 0, 0) is True
    assert isinstance(game.board.Grid[0][0], Knight)


# insufficient material
def kings_only_game():
    game = empty_game()
    game.board.Grid[7][4] = King("White")
    game.board.Grid[0][4] = King("Black")
    return game


def test_starting_position_is_not_a_draw():
    assert Game().draw_reason() is None


def test_king_vs_king_is_a_draw():
    game = kings_only_game()
    assert game.draw_reason() == "insufficient_material"
    assert game.game_status() == "insufficient_material"


def test_king_and_minor_piece_vs_king_is_a_draw():
    for minor in (Bishop, Knight):
        game = kings_only_game()
        game.board.Grid[4][4] = minor("White")
        assert game.is_insufficient_material() is True


def test_bishops_on_same_colour_squares_is_a_draw():
    game = kings_only_game()
    game.board.Grid[4][4] = Bishop("White")   # (4+4) even
    game.board.Grid[2][2] = Bishop("Black")   # (2+2) even
    assert game.is_insufficient_material() is True


def test_bishops_on_opposite_colour_squares_is_not_a_draw():
    game = kings_only_game()
    game.board.Grid[4][4] = Bishop("White")   # even
    game.board.Grid[2][3] = Bishop("Black")   # odd
    assert game.is_insufficient_material() is False


def test_enough_material_to_mate():
    for extra in ([Rook("White")], [Queen("Black")], [Pawn("White")], [Knight("White"), Knight("White")]):
        game = kings_only_game()
        for i, piece in enumerate(extra):
            game.board.Grid[4][i] = piece
        assert game.is_insufficient_material() is False


# fifty-move rule
def test_fifty_move_rule():
    game = castling_game()
    game.halfmove_clock = 99
    assert game.attempt_move(7, 7, 6, 7) is True   # quiet rook move: 100th half-move
    assert game.draw_reason() == "fifty_move"
    assert game.game_status() == "fifty_move"


def test_capture_resets_fifty_move_clock():
    game = castling_game()
    game.board.Grid[3][7] = Pawn("Black")
    game.halfmove_clock = 99
    assert game.attempt_move(7, 7, 3, 7) is True   # rook captures the pawn
    assert game.halfmove_clock == 0
    assert game.draw_reason() is None


def test_pawn_move_resets_fifty_move_clock():
    game = Game()
    game.halfmove_clock = 99
    assert game.attempt_move(6, 4, 4, 4) is True
    assert game.halfmove_clock == 0


def test_quiet_moves_count_up():
    game = Game()
    assert game.attempt_move(7, 6, 5, 5)   # knight move
    assert game.attempt_move(0, 6, 2, 5)
    assert game.halfmove_clock == 2


# threefold repetition
def shuffle_knights(game):
    assert game.attempt_move(7, 6, 5, 5)   # Nf3
    assert game.attempt_move(0, 6, 2, 5)   # Nf6
    assert game.attempt_move(5, 5, 7, 6)   # Ng1
    assert game.attempt_move(2, 5, 0, 6)   # Ng8


def test_threefold_repetition():
    game = Game()
    shuffle_knights(game)                  # start position seen twice
    assert game.draw_reason() is None
    shuffle_knights(game)                  # three times
    assert game.draw_reason() == "repetition"
    assert game.game_status() == "repetition"


def test_no_moves_after_a_draw():
    game = Game()
    shuffle_knights(game)
    shuffle_knights(game)
    assert game.attempt_move(6, 4, 4, 4) is False


def test_lost_castling_rights_make_a_different_position():
    game = castling_game()

    def cycle():
        assert game.attempt_move(7, 7, 6, 7)   # rook up
        assert game.attempt_move(0, 4, 0, 5)   # king right
        assert game.attempt_move(6, 7, 7, 7)   # rook back
        assert game.attempt_move(0, 5, 0, 4)   # king back

    cycle()
    cycle()
    # the board looked like the start three times, but castling rights
    # were lost after the first cycle, so only two real repeats so far
    assert game.draw_reason() is None
    # the position after "rook up, king right" has now happened in cycles 1 and 2
    # with the same rights, so playing it a third time is a draw
    assert game.attempt_move(7, 7, 6, 7)
    assert game.attempt_move(0, 4, 0, 5)
    assert game.draw_reason() == "repetition"
