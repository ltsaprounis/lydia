"""Python chess cli"""
import argparse

CHESS_SYMBOLS = [
    # white
    "♔", # king
    "♕", # queen
    "♖", # rook
    "♗", # bishop
    "♘", # knight
    "♙", # pawn 

    # black
    "♚", # king
    "♛", # queen
    "♜", # rook
    "♝", # bishop
    "♞", # knight
    "♟", # pawn 
]

# Following the fen notation. 
CHESS_CHARS = [
    # white
    "K", # king
    "Q", # queen
    "R", # rook
    "B", # bishop
    "N", # knight
    "P", # pawn 

    # black
    "k", # king
    "q", # queen
    "r", # rook
    "b", # bishop
    "n", # knight
    "p", # pawn 
]

symbol_to_char = dict(zip(CHESS_SYMBOLS, CHESS_CHARS))
char_to_symbol = dict(zip(CHESS_CHARS, CHESS_SYMBOLS))

# TODO: will have to remove this later, keeping it for now in case it's useful for
# debugging.
def fen_to_board_old(fen: str) -> str:
    """Prints the board from a fen string.

    Examples
    --------
    >>> print(fen_to_board("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"))
    8 r n b q k b n r
    7 p p p p p p p p
    6 . . . . . . . .
    5 . . . . . . . .
    4 . . . . . . . .
    3 . . . . . . . .
    2 P P P P P P P P
    1 R N B Q K B N R
      a b c d e f g h
    >>> print(fen_to_board(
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
    >>> print(fen_to_board_repr("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"))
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
    >>> print(fen_to_board_repr(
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
            new_s = f"\n{row} "
        elif row == 0:
            pass
        elif (row + col) % 2 == 1:
            # if the row is even and the col is odd then the square is white
            new_s = f"\x1b[38;5;0m\x1b[48;5;41m {s} \x1b[0m"

        elif (row + col) % 2 == 0:
            # if the row is even and the col is even then the square is black
            new_s = f"\x1b[38;5;0m\x1b[48;5;230m {s} \x1b[0m"

        col += 1
        new_board += new_s

    new_board = new_board.replace(".", " ")
    new_board += " a  b  c  d  e  f  g  h "

    return new_board

if  __name__ == "__main__":
    # print the board from whites perspective from a FEN string
    parser = argparse.ArgumentParser()
    parser.add_argument("--fen", type=str)
    args = parser.parse_args()
    fen = args.fen

    print(format_board(fen_to_board(fen)))

