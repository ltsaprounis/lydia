"""Tests for main functions."""

import pytest

from lydia.main import (
    Position,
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
