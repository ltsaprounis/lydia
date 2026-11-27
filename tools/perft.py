"""Utils for the chess engine.

Requires development dependencies to run comparisons against python chess.
"""

import argparse
from enum import Enum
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


logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# TODO: I need functions for Move to uci move and vice versa and the same for board
# repr to FEN

# TODO: Create a json doc of known / correct positions and perft results at different
# depths or use this txt file instead:
# https://www.madchess.net/wp-content/uploads/tests/TestPositions.txt

class TerminalColor:
    GREEN = "\033[92m"
    RED = "\033[91m"
    NORMAL = "\033[00m"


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
    logger.debug(f"{len(moves)} initial moves in perft:\n{[move_to_uci(m) for m in moves]}")
    for move in moves:
        _pos = make_move(move=move, pos=pos)
        n_moves += perft(_pos, depth - 1) if _pos else 0
    return n_moves


def divide(pos: Position, depth: int) -> dict[str, int]:
    """Runs a perft test and returns a dict of the count for each move at depth - 1."""
    move_perft = {}
    moves = list(gen_legal_moves(pos=pos))
    for move in moves:
        _pos = make_move(move=move, pos=pos)
        move_perft[move_to_uci(move)] = (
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


def _color_diff(result: int, reference: int) -> str:
    """Colors the diff green if the same, red if not."""
    return TerminalColor.GREEN if result == reference else TerminalColor.RED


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
    t0 = perf_counter_ns()
    n = perft(pos, depth)
    duration = perf_counter_ns() - t0
    logging.info(f"perft completed, n={n:,}, duration {duration / (10**9)} sec")

    div_result = divide(pos, depth)
    div_sum = sum(div_result.values())
    # assert n == div_sum, f"perft {n: ,} is not matching divide sum {div_sum: ,}"
    if n != div_sum:
        logger.warning(f"perft {n: ,} is not matching divide sum {div_sum: ,}")

    # python-chess benchmark
    chess_pos = chess.Board(fen=fen)
    chess_n = _python_chess_perft(pos=chess_pos, depth=depth)
    chess_divide = _python_chess_divide(pos=chess_pos, depth=depth)
    assert chess_n == sum(chess_divide.values()), "python chess perft is not matching divide sum"


    print(f"{_color_diff(n, chess_n)}Perft result: {n:,}")
    print(
        (f"> reference is {chess_n: ,}, diff is {chess_n - n: ,}" if n != chess_n else "")
        + TerminalColor.NORMAL
    )
    print(f"> Duration: {duration} nanoseconds ({duration / (10**9)} seconds)")
    print("> Divide:")
    moves = list(set(div_result.keys()).union(set(chess_divide)))
    for move in moves:
        # TODO: Add the FEN here for easier debugging.
        n_pos_result = div_result.get(move, None)
        n_pos_reference = chess_divide.get(move, None)
        if n_pos_result is None:
            print(
                f"   {TerminalColor.RED} {move}: Move in reference but not in result divide"
            )
        elif n_pos_reference is None:
            print(
                f"   {TerminalColor.RED} {move}: Move in result but not in reference divide"
            )
        else:
            print(
                f"    {_color_diff(n_pos_result, n_pos_reference)}{move}: {n_pos_result:,}"
                + (
                    f" (reference {n_pos_reference: ,}, diff is {n_pos_reference - n_pos_result: ,})"
                    if n_pos_reference != n_pos_result else ""
                )
            )

        # board from python-chess
        try:
            chess_pos = chess.Board(fen=fen)
            chess_pos.push_uci(move)
            chess_fen = chess_pos.fen()
            print(f"        > FEN: {chess_fen}{TerminalColor.NORMAL}")
            chess_pos.pop()
        except chess.IllegalMoveError:
            print(f"        > ILLEGAL MOVE!!!")

