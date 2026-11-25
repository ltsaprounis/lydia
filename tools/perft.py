"""Utils for the chess engine.

Requires development dependencies to run comparisons against python chess.
"""

import argparse
from time import perf_counter_ns
from copy import deepcopy
import logging

import chess

from lydia.constants import STARTING_FEN
from lydia.main import (
    Position,
    Move,
    fen_to_position_repr,
    make_move,
    gen_legal_moves,
    move_to_uci,
)


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# TODO: I need functions for Move to uci move and vice versa and the same for board
# repr to FEN

# TODO: Create a json doc of known / correct positions and perft results at different
# depths or use this txt file instead:
# https://www.madchess.net/wp-content/uploads/tests/TestPositions.txt


def perft(pos: Position, depth: int) -> int:
    """Runs a perft test.

    For more info see: # https://www.chessprogramming.org/Perft
    """
    n_moves = 0
    if depth == 0:
        # If you reach depth zero you simply count the move you're at, it's the end of
        # the recursion.
        return 1
    # TODO: Why did I make this a list? this returns a generator anyway...
    moves = list(gen_legal_moves(pos=pos))
    for move in moves:
        _pos = make_move(move=move, pos=pos)
        n_moves += perft(_pos, depth - 1) if _pos else 0
    return n_moves


def divide(pos: Position, depth: int) -> dict[Move, int]:
    """Runs a perft test and returns a dict of the count for each move at depth - 1."""
    move_perft = {}
    moves = list(gen_legal_moves(pos=pos))
    for move in moves:
        _pos = make_move(move=move, pos=pos)
        move_perft[move] = (
            perft(pos=_pos, depth=depth - 1) if _pos is not None else 0
        )
    return move_perft


def _python_chess_perft(pos: chess.Board, depth: int) -> int:
    """Runs a perft from python chess for comparisons."""
    n_moves = 0
    if depth == 0:
        # If you reach depth zero you simply count the move you're at, it's the end of
        # the recursion.
        return 1
    moves = pos.generate_legal_moves()
    for move in moves:
        pos.push(move)
        n_moves += _python_chess_perft(pos, depth - 1) if pos else 0
        pos.pop()
    return n_moves


def _python_chess_divide(pos: chess.Board, depth: int) -> dict[str, int]:
    """Runs divide from python chess for comparisons."""
    move_perft = {}
    moves = pos.generate_legal_moves()
    for move in moves:
        pos.push(move)
        move_perft[move.uci()] = _python_chess_perft(pos=pos, depth=depth - 1)
        pos.pop()
    return move_perft




if __name__ == "__main__":
    parser = argparse.ArgumentParser("Perft test runner")
    parser.add_argument(
        "--fen",
        type=str,
        required=False,
        default=STARTING_FEN,
        help="FEN for starting position. If not specified, initial position is used.",
    )
    parser.add_argument(
        "--depth",
        type=int,
        required=False,
        default=5,
        help="depth for Perft test, if not specified, 5 is used.",
    )

    parser = parser.parse_args()
    fen = parser.fen
    depth = parser.depth

    pos = fen_to_position_repr(fen)
    # TODO: Add timer
    t0 = perf_counter_ns()
    n = perft(pos, depth)
    duration = perf_counter_ns() - t0
    print(f"Perft result: {n:,}")
    print(f"Duration: {duration} nanoseconds ({duration / (10**9)} seconds)")
    div_result = divide(pos, depth)
    div_sum = sum(div_result.values())
    assert n == div_sum, f"perft {n: ,} is not matching divide sum {div_sum: ,}"
    print("Divide:")
    for move, n_pos in div_result.items():
        # TODO: Add the FEN here for easier debugging.
        uci_move = move_to_uci(move)
        print(f"{uci_move}: {n_pos:,}")

    # python-chess perft
    chess_pos = chess.Board(fen=fen)
    chess_perft = _python_chess_perft(pos=chess_pos, depth=depth)
    chess_divide = _python_chess_divide(pos=chess_pos, depth=depth)
    assert chess_perft == sum(chess_divide.values()), "python chess perft is not matching divide sum"
    print(f"python chess perft: {chess_perft: ,}")
    print(chess_divide)

