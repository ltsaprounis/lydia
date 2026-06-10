"""Tests for main functions."""

import pytest

from lydia.constants import STARTING_FEN
from lydia.main import (
    Position,
    Move,
    gen_legal_moves,
    make_move,
    fen_to_position_repr,
    get_square_coordinates,
    get_square_index,
)

# TODO: Add tests for all move generation edge cases (en-passant, castling, promotions
# etc.)


def test_square_index_coordinates_inverse() -> None:
    """Tests that get_square_index and get square_coordinates are inverses"""
    for i in [20, 25, 77, 80, 109]:
        assert get_square_index(*get_square_coordinates(i)) == i
    return None


@pytest.mark.parametrize(
    "fen, pos",
    [
        (
            "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
            Position(
                board=(
                    "#########\n"
                    "#########\n"
                    "#rnbqkbnr\n"
                    "#pppppppp\n"
                    "#........\n"
                    "#........\n"
                    "#........\n"
                    "#........\n"
                    "#PPPPPPPP\n"
                    "#RNBQKBNR\n"
                    "#########\n"
                    "#########\n"
                ),
                player="w",
                castling_rights="KQkq",
                enpassant_square=None,
            ),
        ),
        (
            "rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2",
            Position(
                board=(
                    "#########\n"
                    "#########\n"
                    "#rnbqkbnr\n"
                    "#pp.ppppp\n"
                    "#........\n"
                    "#..p.....\n"
                    "#....P...\n"
                    "#........\n"
                    "#PPPP.PPP\n"
                    "#RNBQKBNR\n"
                    "#########\n"
                    "#########\n"
                ),
                player="w",
                castling_rights="KQkq",
                enpassant_square=43,
            ),
        ),
    ],
)
def test_fen_to_position_repr(fen, pos):
    """Tests that a FEN string is converted to a Position object correctly."""
    assert pos == fen_to_position_repr(fen=fen)
    return None


# TODO: Add tests for make_move
# TODO: Add tests for gen_pseudolegal_moves
# TODO: Add tests for gen_legal_moves


def test_fen_vs_make_move_state():
    """Tests a bug in initialising the same position vs getting there with moves."""
    fen = "rnbqkbnr/ppp1pppp/3p4/1B6/4P3/8/PPPP1PPP/RNBQK1NR b KQkq - 0 1"
    fen_pos = fen_to_position_repr(fen)
    pos = fen_to_position_repr(STARTING_FEN)
    moves_sequence = [Move(85, 65, ""), Move(34, 44, ""), Move(96, 52, "")]
    for m in moves_sequence:
        pos = make_move(move=m, pos=pos)
        assert pos is not None
    # board
    assert fen_pos.board == pos.board
    # player turn
    assert fen_pos.player == pos.player
    # castling rights
    assert fen_pos.castling_rights == pos.castling_rights

    # check that we get the same number of legal moves
    fen_pos_legal_moves = list(gen_legal_moves(fen_pos))
    pos_legal_moves = list(gen_legal_moves(pos))
    assert len(fen_pos_legal_moves) == len(pos_legal_moves)

