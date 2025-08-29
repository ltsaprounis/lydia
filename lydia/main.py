"""Python chess cli"""
import argparse
from typing import Optional

from lydia.constants import *


#TODOs:
# 1. Show the legal moves in different color for a selected piece.
# 2. Play a game move to move with a waiting period


# TODO: will have to remove this later, keeping it for now in case it's useful for
# debugging.
def fen_to_board_old(fen: str) -> str:
    """Prints the board from a fen string.

    Examples
    --------
    >>> print(fen_to_board_old("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"))
    8 r n b q k b n r
    7 p p p p p p p p
    6 . . . . . . . .
    5 . . . . . . . .
    4 . . . . . . . .
    3 . . . . . . . .
    2 P P P P P P P P
    1 R N B Q K B N R
      a b c d e f g h
    >>> print(fen_to_board_old(
    ...     "rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2")
    ... )
    8 r n b q k b n r
    7 p p . p p p p p
    6 . . . . . . . .
    5 . . p . . . . .
    4 . . . . P . . .
    3 . . . . . N . .
    2 P P P P . P P P
    1 R N B Q K B . R
      a b c d e f g h
    """
    pos = fen.split()[0]

    board = "8"
    rank_count = 8
    for s in pos:
        if s == "/":
            rank_count -= 1
            board += f"\n{rank_count}"
        elif s.isnumeric():
            board += (int(s)) * " ."
        elif s in CHESS_CHARS:
            board += " " + s
        else:
            raise ValueError(f"{s} is not a valid character for the position part of FEN")

    board += "\n  a b c d e f g h"

    return board


def fen_to_board(fen: str) -> str:
    """Prints the board from a fen string.

    Examples
    --------
    >>> print(fen_to_board("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"))
    #########
    #########
    #rnbqkbnr
    #pppppppp
    #........
    #........
    #........
    #........
    #PPPPPPPP
    #RNBQKBNR
    #########
    #########
    <BLANKLINE>
    >>> print(fen_to_board(
    ...     "rnbqkbnr/pp1ppppp/8/2p5/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2")
    ... )
    #########
    #########
    #rnbqkbnr
    #pp.ppppp
    #........
    #..p.....
    #....P...
    #.....N..
    #PPPP.PPP
    #RNBQKB.R
    #########
    #########
    <BLANKLINE>
    """
    pos = fen.split()[0]
    board = 2 * (9 * "#" + "\n")
    board += "#"
    for s in pos:
        if s == "/":
            board += f"\n#"
        elif s.isnumeric():
            board += (int(s)) * "."
        elif s in CHESS_CHARS:
            board += s
        else:
            raise ValueError(f"{s} is not a valid character for the position part of FEN")
    board += 2 * ("\n" + 9 * "#")
    board += "\n"
    return board


def format_board(board: str) -> str:
    """Formats the board string to look more like a chess board."""
    board = board.replace("#", "")
    board = board[2:-2]
    for char, symbol in char_to_symbol.items():
        board = board.replace(char, symbol)

    new_board = "8 "
    row = 8
    col = 1
    for s in board:
        new_s = s
        if s == "\n":
            row -= 1
            col = 0
            if row != 0:
                new_s = f"\n{row} "
        elif (row + col) % 2 == 1:
            # if the row is even and the col is odd then the square is white
            new_s = f"\x1b[38;5;0m\x1b[48;5;230m {s} \x1b[0m"
        elif (row + col) % 2 == 0:
            # if the row is even and the col is even then the square is black
            new_s = f"\x1b[38;5;0m\x1b[48;5;41m {s} \x1b[0m"

        col += 1
        new_board += new_s

    new_board = new_board.replace(".", " ")
    new_board += "   a  b  c  d  e  f  g  h "

    return new_board


def get_square_index(row: int, col: int) -> int:
    """Get the position of the square in the 10x12 board representation string.

    Note: the row and column indeces start at 0, hence they go from 0 to 7.

    Examples:
    >>> from lydia.constants import STARTING_BOARD
    >>> STARTING_BOARD[get_square_index(0, 0)]
    'r'
    >>> STARTING_BOARD[get_square_index(7, 7)]
    'R'
    >>> STARTING_BOARD[get_square_index(0, 3)]
    'q'
    >>> STARTING_BOARD[get_square_index(7, 3)]
    'Q'

    Parameters
    ----------
    row : int
    col : int

    Returns
    -------
    int
    """
    # 19 elements in the top blank rows and one blank element in the first valid row.
    pos = 20 + row * 10 + col + 1
    return pos


# TODO: consider refactoring this and/or merging it with format_board.
def color_squares(
    board: str,
    squares: list[tuple[int, int]],
    colors: tuple[str, str]=("\x1b[38;5;0m\x1b[48;5;209m", "\x1b[38;5;0m\x1b[48;5;160m"),
    focus_square: Optional[tuple[int, int]] = None,
    focus_square_colors: tuple[str, str] = (
        "\x1b[38;5;0m\x1b[48;5;123m",
        "\x1b[38;5;0m\x1b[48;5;26m"
    )
) -> str:
    """Formats the board and colors some specific squares."""
    board = board.replace("#", "")
    board = board[2:-2]
    for char, symbol in char_to_symbol.items():
        board = board.replace(char, symbol)

    new_board = "8 "
    row = 8
    col = 1
    for s in board:
        new_s = s
        if s == "\n":
            row -= 1
            col = 0
            if row != 0:
                new_s = f"\n{row} "
        elif (row + col) % 2 == 1:
            # if the row is even and the col is odd then the square is white
            if (row - 1, col - 1) in squares:
                new_s = f"{colors[0]} {s} \x1b[0m"
            elif (row - 1, col - 1) == focus_square:
                new_s = f"{focus_square_colors[0]} {s} \x1b[0m"
            else:
                new_s = f"\x1b[38;5;0m\x1b[48;5;230m {s} \x1b[0m"
        elif (row + col) % 2 == 0:
            # if the row is even and the col is even then the square is black
            if (row - 1, col - 1) in squares:
                new_s = f"{colors[1]} {s} \x1b[0m"
            elif (row - 1, col - 1) == focus_square:
                new_s = f"{focus_square_colors[1]} {s} \x1b[0m"
            else:
                new_s = f"\x1b[38;5;0m\x1b[48;5;41m {s} \x1b[0m"

        col += 1
        new_board += new_s

    new_board = new_board.replace(".", " ")
    new_board += "   a  b  c  d  e  f  g  h "

    return new_board


def get_square_index(row: int, col: int) -> int:
    """Get the position of the square in the 10x12 board representation string.

    Note: the row and column indeces start at 0, hence they go from 0 to 7.

    Examples:
    >>> from lydia.constants import STARTING_BOARD
    >>> STARTING_BOARD[get_square_index(0, 0)]
    'R'
    >>> STARTING_BOARD[get_square_index(7, 7)]
    'r'
    >>> STARTING_BOARD[get_square_index(0, 3)]
    'Q'
    >>> STARTING_BOARD[get_square_index(7, 3)]
    'q'

    Parameters
    ----------
    row : int
    col : int

    Returns
    -------
    int
    """
    # 19 elements in the top blank rows and one blank element in the first valid row.
    pos = 90 - row * 10 + col + 1
    return pos


def get_square_coordinates(idx) -> tuple[int, int]:
    """Get the position of the square in the 10x12 board representation string.

    Note: this should be the inverse of the get_square_index function above
    """
    return 9 - int(idx / 10), idx % 10 - 1


def get_legal_squares(piece_pos: int, board: str) -> list[int]:
    """Makes a list of legal squares for the piece in a position."""
    piece = board[piece_pos]
    piece_white = piece.isupper()
    piece_type = piece.upper()
    # Knights
    legal_squares = []
    
    if piece_type in ("N", "K"):
        for move in PIECE_MOVES[piece_type]:
            target_square_pos = piece_pos + move
            target_square_str = board[target_square_pos]
            # if the target square is empty the piece can go there.
            if target_square_str == ".":
                legal_squares.append(target_square_pos)
            # if the target square is out of bounds the piece can't go
            elif target_square_str in ("#", "\n"):
                pass
            # if the target square is occupied by an opposite color piece then we can go
            elif piece_white ^ target_square_str.isupper():
                legal_squares.append(target_square_pos)
    elif piece_type == "P":
        # 2 moves if you're white and you're on 2* or black and you're on 7*
        # takes if enemy piece is on the direct diagonals
        # takes if en-passant square is on the direct diaganals
        # promotions
        pass

    # sliding pieces
    elif piece_type in ("R", "B", "Q"):
        print(f"piece_type {piece_type}")
        for move in PIECE_MOVES[piece_type]:
            # check the first move in that direction
            target_square_pos = piece_pos + move
            # print(f"target_square_pos {target_square_pos} - {get_square_coordinates(target_square_pos)}")
            target_square_str = board[target_square_pos]
            # print(f"target_square_str {target_square_str}")
            takes = (
                    (target_square_str not in ("#", "\n"))
                    and
                    (piece_white ^ target_square_str.isupper())
                )
            # print(f"move_valid {move_valid}")
            while (target_square_str == "."):
                # if the previous move was valid, add it to the list
                legal_squares.append(target_square_pos)
                # generate the next move
                target_square_pos += move
                target_square_str = board[target_square_pos]
                # todo: this is wrong, if takes, I need to stop
                takes = (
                    (target_square_str not in ("#", "\n"))
                    and
                    (piece_white ^ target_square_str.isupper())
                )
            if takes:
                legal_squares.append(target_square_pos)

    return legal_squares


if  __name__ == "__main__":
    # print the board from whites perspective from a FEN string
    parser = argparse.ArgumentParser()
    parser.add_argument("--fen", type=str)
    args = parser.parse_args()
    fen = args.fen
    
    board = fen_to_board(fen)

    print(format_board(board))

    # show the possible moves for all knights in the game
    focus_squares = [
        get_square_coordinates(i) for i, s in enumerate(board) if s.upper() in ("R", "N", "B", "Q", "K")
    ]
    for row, col in focus_squares:
        legal_squares = [
            get_square_coordinates(i) 
            for i in get_legal_squares(get_square_index(row, col), fen_to_board(fen))
        ]
        print(legal_squares)
        print(color_squares(
            fen_to_board(fen), squares=legal_squares, focus_square=(row, col))
        )

