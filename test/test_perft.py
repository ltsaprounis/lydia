"""Perft tests for move generation.

Positions taken from:
1. https://www.chessprogramming.net/perfect-perft/
"""

import pytest

from lydia.main import fen_to_position_repr
from tools.perft import perft


@pytest.mark.parametrize(
    argnames=("fen", "depth", "reference"),
    argvalues=(
        # Positions below are from https://www.chessprogramming.net/perfect-perft/
        # Castle Rights
        ("r3k2r/1b4bq/8/8/8/8/7B/R3K2R w KQkq - 0 1", 4, 1274206),
        # Castling Prevented
        ("r3k2r/8/3Q4/8/8/5q2/8/R3K2R b KQkq - 0 1", 4, 1720476),
        # Stalemate & Checkmate
        ("8/8/2k5/5q2/5n2/8/5K2/8 b - - 0 1", 4, 23527),
        # Discovered Check
        ("8/8/1P2K3/8/2n5/1q6/8/5k2 b - - 0 1", 5, 1004658),
        # starting position, at the momment depth 5 takes around 30 sec.
        ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", 5, 4_865_609),
        # Illegal ep move #1
        ("3k4/3p4/8/K1P4r/8/8/8/8 b - - 0 1", 6, 1_134_888),
        # Illegal ep move #2
        ("8/8/4k3/8/2p5/8/B2P2K1/8 w - - 0 1", 6, 1015133),
        # EP Capture Checks Opponent
        ("8/8/1k6/2b5/2pP4/8/5K2/8 b - d3 0 1", 6, 1440467),
        # Short Castling Gives Check
        ("5k2/8/8/8/8/8/8/4K2R w K - 0 1", 6, 661072),
        # Long Castling Gives Check
        ("3k4/8/8/8/8/8/8/R3K3 w Q - 0 1", 6, 803711),
        # Promote out of Check
        ("2K2r2/4P3/8/8/8/8/8/3k4 w - - 0 1", 6, 3821001),
        # Promote to give check
        ("4k3/1P6/8/8/8/8/K7/8 w - - 0 1", 6, 217342),
        # Under Promote to give check
        ("8/P1k5/K7/8/8/8/8/8 w - - 0 1", 6, 92683),
        # Self Stalemate
        ("K1k5/8/P7/8/8/8/8/8 w - - 0 1", 6, 2217),
        # Stalemate & Checkmate
        ("8/k1P5/8/1K6/8/8/8/8 w - - 0 1", 7, 567584),
        # These are sorted based on nodes, the last 4 will take a very long time.
        ("1k6/1b6/8/8/7R/8/8/4K2R b K - 0 1", 5, 1_063_513),
        # ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", 6, 119_060_324),
        # ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -", 7, 178_633_661),
        # ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -", 5, 193_690_690),
        # ("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", 6, 706_045_033),
    ),
)
def test_perft(fen: str, depth: int, reference: int) -> None:
    """Perft tests for move generation."""
    pos = fen_to_position_repr(fen)
    n = perft(pos=pos, depth=depth)
    assert n == reference
