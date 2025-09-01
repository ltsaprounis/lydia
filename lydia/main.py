"""Python chess cli"""
import argparse
from typing import Optional
import fileinput
from collections import namedtuple

from lydia.constants import *


#TODOs:
# 1. Show the legal moves in different color for a selected piece.
# 2. Play a game move to move with a waiting period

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


# TODO: consider refactoring this and/or merging it with format_board.
def format_board(
    board: str,
    move_squares: Optional[list[tuple[int, int]]]=None,
    move_squares_colors: tuple[str, str]=(
        "\x1b[38;5;0m\x1b[48;5;209m", "\x1b[38;5;0m\x1b[48;5;160m"
    ),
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

    move_squares = move_squares if move_squares else []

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
            if (row - 1, col - 1) in move_squares:
                new_s = f"{move_squares_colors[0]} {s} \x1b[0m"
            elif (row - 1, col - 1) == focus_square:
                new_s = f"{focus_square_colors[0]} {s} \x1b[0m"
            else:
                new_s = f"\x1b[38;5;0m\x1b[48;5;230m {s} \x1b[0m"
        elif (row + col) % 2 == 0:
            # if the row is even and the col is even then the square is black
            if (row - 1, col - 1) in move_squares:
                new_s = f"{move_squares_colors[1]} {s} \x1b[0m"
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
    legal_squares = []
    takes = lambda x: (
        (x not in "#.\n")
        and
        (piece_white ^ x.isupper())
    )
    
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
        # 2 moves if you're white and you're on 1* or black and you're on 7*
        # takes if enemy piece is on the direct diagonals
        # takes if en-passant square is on the direct diaganals
        # promotions
        row = 9 - int(piece_pos / 10)
        base_move = N if piece_white else S
        # 2 square moves
        if piece_white and (row == 1):
            target_square_pos = piece_pos + 2 * base_move
            if board[target_square_pos] == ".":
                legal_squares.append(target_square_pos)
        elif (not piece_white) and (row == 6):
            target_square_pos = piece_pos + 2 * base_move
            if board[target_square_pos] == ".":
                legal_squares.append(target_square_pos)
        # captures
        captures = (piece_pos + base_move + W, piece_pos + base_move + E)
        for target_square_pos in captures:
            if takes(board[target_square_pos]):
                raise ValueError("wtf")
                legal_squares.append(target_square_pos)
        # normal move
        target_square_pos = piece_pos + base_move
        if board[target_square_pos] == ".":
            legal_squares.append(target_square_pos)
        # TODO:
        # 1. en-passant 
        # 2. promotion (I'll need to change to the move format.

    # sliding pieces
    elif piece_type in ("R", "B", "Q"):
        print(f"piece_type {piece_type}")
        for move in PIECE_MOVES[piece_type]:
            # check the first move in that direction
            target_square_pos = piece_pos + move
            target_square_str = board[target_square_pos]
            while (target_square_str == "."):
                # if the previous move was valid, add it to the list
                legal_squares.append(target_square_pos)
                # generate the next move
                target_square_pos += move
                target_square_str = board[target_square_pos]
            if takes(target_square_str):
                legal_squares.append(target_square_pos)

    return legal_squares


if  __name__ == "__main__":
    # print the board from whites perspective from a FEN string
    parser = argparse.ArgumentParser()
    parser.add_argument("--fen", type=str)
    args = parser.parse_args()
    fen = args.fen

    board = fen_to_board(fen)

    # This will "listen" to stdin and will execute commands based on the key words in
    # the input.
    for line in fileinput.input("-"):
        if line.strip() == "exit":
            break
        elif line.strip() == "showboard":
            print(format_board(board), flush=True)
        elif line.strip().split()[0] == "showmoves":
            focus_square = line.strip().split()[1]
            row, col = int(focus_square[1]) - 1, ord(focus_square[0]) - 97
            move_squares = [
                get_square_coordinates(i)
                for i in get_legal_squares(
                    get_square_index(row=row, col=col),
                    board=board
                )
            ]
            print(
                format_board(
                    board=board,
                    move_squares=move_squares,
                    focus_square=(row, col)
                ),
                flush=True
            )
        else:
            print("ERROR: command not supported")

    # print(format_board(board))

    # # show the possible moves for all knights in the game
    # focus_squares = [
    #     get_square_coordinates(i) for i, s in enumerate(board)
    #     if s.upper() in ("R", "N", "B", "Q", "K")
    # ]
    # for row, col in focus_squares:
    #     legal_squares = [
    #         get_square_coordinates(i) 
    #         for i in get_legal_squares(get_square_index(row, col), fen_to_board(fen))
    #     ]
    #     print(legal_squares)
    #     print(format_board(
    #         fen_to_board(fen), move_squares=legal_squares, focus_square=(row, col))
    #     )
