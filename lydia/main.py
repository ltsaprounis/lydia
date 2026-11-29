"""Python chess cli"""

import argparse
import fileinput
import logging
from typing import Callable, Iterator, Literal, NamedTuple, Optional

from lydia.constants import *

# TODO:
# - Show the legal moves in different color for a selected piece.
# - Implement a position object that will keep track of the game state
# - Implement make move command (takes a move and a position and returns a new positon).
# - First step move generation for all pieces (first step of pseudolegal).
# - Add a util function that checks if a square is attacked. This will be used to check
#   if the king is in check or if the squares the king will go through during castling
#   are attacked. (rules reminder: the king can't move through check)
# * Might be a good idea to keep track where each king is in a position and update
#   it only when the king moves (or castles). This way we can very quickly check for
#   checks after each move (for the pseudolegal move generation checks).
# * Looks like it's a good idea to have separate make_move and move_genaration moves for
#   black and white, a good approach that leads to less code overall but separate,
#   functions and the associated performance gains, might be to use partial functions.
#   It will be complicated however to manage the square coordinates etc. for both colors
#   with partial functions. TBC if we do this.
# * Do proper logging
# * Board state to FEN
# - Benchmarking move generation with python-chess.
# - perft tests
# * Add a Counter for board postions for repetition rules.
# * PGN exporting
# * Random move player
# * Automated game between 2 random players.
# * consider switching \n to # in order to make some checks faster.

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


# Main objects for the game. Might refactor into more OOP later, but considering
# I want to translate this to C at some point, it might be a good idea to skip OOP
# completely.
# Why namedtuples and not dataclasses or somehting else?
# https://stackoverflow.com/questions/51671699/data-classes-vs-typing-namedtuple-primary-use-cases
class Move(NamedTuple):
    """Move - NamedTuple

    Attributes
    ----------
    source : source square index (int)
    target : target square index (int)
    promotion : what piece to promote to (Literal["Q", "R", "B", "N", ""])

    """

    source: int
    target: int
    promotion: Literal["Q", "R", "B", "N", ""]


# Each position should probably have a value too, this will make the search easier.
class Position(NamedTuple):
    """Board position - Named Tuple

    Attributes
    ----------
    board : the board representation (str)
    player : whose player turn it is (Literal["w", "b"])
    castling_rights : FEN string of castling rights (str)
    enpassant_square : index of the enpasant square (int | None)

    """

    board: str
    player: Literal["w", "b"]
    castling_rights: str
    enpassant_square: int | None


def fen_to_position_repr(fen: str) -> Position:
    """Converts a fen string to a Position namedtuple."""
    # some FEN strings are missing the move, half move counts
    fen_splitted = fen.split(" ")
    if len(fen_splitted) == 4:
        pos, player, castling, enpassant = fen_splitted
    elif len(fen_splitted) == 6:
        pos, player, castling, enpassant, _, _ = fen_splitted
    else:
        raise ValueError("FEN string doesn't have the right number of parts")

    board = 2 * (9 * "#" + "\n")
    board += "#"
    for s in pos:
        if s == "/":
            board += "\n#"
        elif s.isnumeric():
            board += (int(s)) * "."
        elif s in CHESS_CHARS:
            board += s
        else:
            raise ValueError(
                f"{s} is not a valid character for the position part of FEN"
            )
    board += 2 * ("\n" + 9 * "#")
    board += "\n"

    if player not in ("w", "b"):
        raise ValueError(
            f"{player} is not a valid character for the player's turn part of FEN"
        )

    enpassant = (
        None
        if enpassant == "-"
        else get_square_index(row=int(enpassant[1]) - 1, col=ord(enpassant[0]) - 97)
    )

    position = Position(
        board=board,
        player=player,
        castling_rights=castling,
        enpassant_square=enpassant,
    )

    return position


def fen_to_board(fen: str) -> str:
    """Converts a fen string to a board.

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
    pos = fen_to_position_repr(fen=fen)
    return pos.board


def format_board(
    board: str,
    move_squares: Optional[list[tuple[int, int]]] = None,
    move_squares_colors: tuple[str, str] = (
        "\x1b[38;5;0m\x1b[48;5;209m",
        "\x1b[38;5;0m\x1b[48;5;160m",
    ),
    focus_square: Optional[tuple[int, int]] = None,
    focus_square_colors: tuple[str, str] = (
        "\x1b[38;5;0m\x1b[48;5;123m",
        "\x1b[38;5;0m\x1b[48;5;26m",
    ),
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
            # if the row is even and the col is odd then the square is white
            if (row - 1, col - 1) in move_squares:
                new_s = f"{move_squares_colors[0]} {s} \x1b[0m"
            elif (row - 1, col - 1) == focus_square:
                new_s = f"{focus_square_colors[0]} {s} \x1b[0m"
            else:
                new_s = f"\x1b[38;5;0m\x1b[48;5;230m {s} \x1b[0m"
        elif (row + col) % 2 == 0:
            # if the row is even and the col is even then the square is black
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

    Examples
    --------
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
    # TODO: raise value Error for bad idx (e.g. higher than max)
    return 9 - int(idx / 10), idx % 10 - 1


def move_to_uci(move: Move) -> str:
    """Converts the internal Move object to the UCI move representation equivalent.

     Examples
    --------
    >>> move_to_uci(Move(source=81, target=61, promotion=""))
    'a2a4'
    """
    # TODO: Add more examples for tests.
    source_row, source_col = get_square_coordinates(idx=move.source)
    target_row, target_col = get_square_coordinates(idx=move.target)
    col_letters = "abcdefgh"
    return (
        col_letters[source_col]
        + str(source_row + 1)
        + col_letters[target_col]
        + str(target_row + 1)
        + move.promotion.lower()
    )


# TODO: board repr to FEN


# TODO: add test that makes sure that make_move has no sideffects in parent position.
def make_move(move: Move, pos: Position) -> Position | None:
    """Make a move and if it's not leaving the king in check, return a new position."""
    source, target, promo = move
    _place_piece: Callable[[str, int, str], str] = (
        lambda board, i, p: board[:i] + p + board[i + 1 :]
    )

    new_board = pos.board
    new_player = "w" if pos.player == "b" else "b"
    new_castling_rights = pos.castling_rights
    new_enpassant_square = None

    moving_piece = pos.board[move.source]
    moving_to = pos.board[target]
    takes = moving_to != "."
    moving_piece_type = moving_piece.upper()
    # TODO: remove assert
    assert moving_piece not in (".", "#", "\n")

    # Remove castling rights if the rook is taken
    if moving_to == "R":
        if ("K" in pos.castling_rights) and (target == 98):
            new_castling_rights = new_castling_rights.replace("K", "")
        elif ("Q" in pos.castling_rights) and (target == 91):
            new_castling_rights = new_castling_rights.replace("Q", "")
    elif moving_to == "r": 
        if ("k" in pos.castling_rights) and (target == 28):
            new_castling_rights = new_castling_rights.replace("k", "")
        elif ("q" in pos.castling_rights) and (target == 21):
            new_castling_rights = new_castling_rights.replace("q", "")

    # make the move and check if it's legal
    new_board = _place_piece(new_board, source, ".")
    new_board = _place_piece(new_board, target, moving_piece)

    # pawn moves, promotions and enpassants
    if moving_piece_type == "P":
        if promo != "":
            new_board = _place_piece(
                new_board,
                target,
                promo.upper() if  pos.player == "w" else promo.lower()
            )
        # en-passant available
        elif pos.player == "w" and (int(source / 10) == 8 and int(target / 10) == 6):
            new_enpassant_square = source + N
        elif pos.player == "b" and (int(source / 10) == 3 and int(target / 10) == 5):
            new_enpassant_square = source + S
        # en-passant capture
        if target == pos.enpassant_square:
            new_board = _place_piece(
                new_board, target + (10 if pos.player == "w" else -10), "."
            )

    # if after the basic move is made the king is in check then the move was not legal
    # in the first place.
    if pos.player == "w" and is_square_attacked_by_black(
        new_board.find("K"), new_board
    ):
        return None
    elif pos.player == "b" and is_square_attacked_by_white(
        new_board.find("k"), new_board
    ):
        return None

    # Castling rights and castling. If the king moves, remove all castling rights for
    # that color. If the move is castling, move the rook in the right square.
    if moving_piece_type == "K":
        if pos.player == "w":
            new_castling_rights = new_castling_rights.replace("K", "").replace("Q", "")

            if (target == 97) and ("K" in pos.castling_rights):
                new_board = _place_piece(new_board, 96, "R")
                new_board = _place_piece(new_board, 98, ".")
            elif target == 93 and ("Q" in pos.castling_rights):
                new_board = _place_piece(new_board, 94, "R")
                new_board = _place_piece(new_board, 91, ".")
        elif pos.player == "b":
            new_castling_rights = new_castling_rights.replace("k", "").replace("q", "")
            if target == 23 and ("q" in pos.castling_rights):
                new_board = _place_piece(new_board, 24, "r")
                new_board = _place_piece(new_board, 21, ".")
            elif target == 27 and ("k" in pos.castling_rights):
                new_board = _place_piece(new_board, 26, "r")
                new_board = _place_piece(new_board, 28, ".")
    # If the rook moves, remove the right side castling rights
    elif moving_piece_type == "R":
        if pos.player == "w":
            if source == 98 and ("K" in new_castling_rights):
                new_castling_rights = new_castling_rights.replace("K", "")
            elif source == 91 and ("Q" in new_castling_rights):
                new_castling_rights = new_castling_rights.replace("Q", "")
        elif pos.player == "b":
            if source == 28 and ("k" in new_castling_rights):
                new_castling_rights = new_castling_rights.replace("k", "")
            elif source == 21 and ("q" in new_castling_rights):
                new_castling_rights = new_castling_rights.replace("q", "")

    return Position(new_board, new_player, new_castling_rights, new_enpassant_square)


# TODO: It's not pretty but it might be better to have a move generator for white and
# another move generator for black, this will make this function faster each turn.
# Why? well, less if / elses and operations in general.
def gen_pseudolegal_moves(piece_pos: int, pos: Position) -> Iterator[Move]:
    """Pseudolegal moves python generator."""
    piece = pos.board[piece_pos]
    piece_white = piece.isupper()
    piece_type = piece.upper()
    takes = lambda x: ((x not in "#.\n") and (piece_white ^ x.isupper()))

    # The castling move is represented as the king moving 2 squares towards the
    # direction of the castling rook.
    if piece == "K":
        if "K" in pos.castling_rights:
            # if either the king, the rook or the square the king needs to pass through
            # attacked squares, castling is not possible.

            # If castling is available we know where the king and rook will be.
            # For the first few developments it's good to have an assert here to
            # make sure that everything works fine.

            # TODO: Remove assert later.
            assert pos.board[95] == "K" and pos.board[98] == "R", (
                f"Kingside castling issue\n{pos.board}"
            )

            # if the squares betwen the rook and the king are empty.
            if pos.board[96] == pos.board[97] == ".":
                # if the king and the square the king will go through
                # are not attacked.
                attacked = False
                for i in [95, 96, 97]:
                    if is_square_attacked_by_black(i, pos.board):
                        attacked = True
                        break
                if not attacked:
                    yield Move(95, 97, "")

        if "Q" in pos.castling_rights:
            # TODO: Remove assert later.
            assert pos.board[95] == "K" and pos.board[91] == "R", (
                f"Queenside castling issue\n{pos.board}"
            )
            # if the squares betwen the rook and the king are empty.
            if pos.board[92] == pos.board[93] == pos.board[94] == ".":
                # if the king and the square the king will go through
                # are not attacked.
                attacked = False
                for i in [93, 94, 95]:
                    if is_square_attacked_by_black(i, pos.board):
                        attacked = True
                        break
                if not attacked:
                    yield Move(95, 93, "")
    elif piece == "k":
        if "k" in pos.castling_rights:
            # TODO: Remove assert later.
            assert pos.board[25] == "k" and pos.board[28] == "r", (
                f"Kingside castling issue\n{pos.board}"
            )

            # if the squares betwen the rook and the king are empty.
            if pos.board[26] == pos.board[27] == ".":
                # if the king and the square the king will go through
                # are not attacked.
                attacked = False
                for i in [25, 26, 27]:
                    if is_square_attacked_by_white(i, pos.board):
                        attacked = True
                        break
                if not attacked:
                    yield Move(25, 27, "")

        if "q" in pos.castling_rights:
            # TODO: Remove assert later.
            assert pos.board[25] == "k" and pos.board[21] == "r", (
                f"Queenside castling issue\n{pos.board}"
            )
            # if the squares betwen the rook and the king are empty.
            if pos.board[22] == pos.board[23] == pos.board[24] == ".":
                # if the king and the square the king will go through
                # are not attacked.
                attacked = False
                for i in [23, 24, 25]:
                    if is_square_attacked_by_white(i, pos.board):
                        attacked = True
                        break
                if not attacked:
                    yield Move(25, 23, "")

    # Kings and knights
    if piece_type in ("N", "K"):
        for move in PIECE_MOVES[piece_type]:
            target_square_pos = piece_pos + move
            target_square_str = pos.board[target_square_pos]
            # if the target square is empty the piece can go there.
            if target_square_str == ".":
                yield Move(piece_pos, target_square_pos, "")
            # if the target square is out of bounds the piece can't go
            elif target_square_str in ("#", "\n"):
                pass
            # if the target square is occupied by an opposite color piece then we can go
            elif piece_white ^ target_square_str.isupper():
                yield Move(piece_pos, target_square_pos, "")

    # Pawns
    elif piece_type == "P":
        # 2 moves if you're white and you're on 1* or black and you're on 7*
        # takes if enemy piece is on the direct diagonals
        # takes if en-passant square is on the direct diaganals
        # promotions
        row = 9 - int(piece_pos / 10)
        base_move = N if piece_white else S

        # 2 square moves
        target_square_pos = piece_pos + 2 * base_move
        in_between_square_pos = piece_pos + base_move
        if (piece_white and (row == 1)) or ((not piece_white) and (row == 6)):
            # issue #3 fix, make sure that the square in the row before the target square
            # is also empty
            if (pos.board[target_square_pos] == ".") and (pos.board[in_between_square_pos] == "."):
                yield Move(piece_pos, target_square_pos, "")

        # captures
        captures = (piece_pos + base_move + W, piece_pos + base_move + E)
        for target_square_pos in captures:
            if takes(pos.board[target_square_pos]):
            # Capture and promote.
                if (piece_white and (row == 6)) or ((not piece_white) and (row == 1)):
                    for promo in ("Q", "R", "N", "B"):
                        yield Move(piece_pos, target_square_pos, promo)
                else:
                    yield Move(piece_pos, target_square_pos, "")

        # moving forward one square.
        target_square_pos = piece_pos + base_move
        if pos.board[target_square_pos] == ".":
            # promotion
            if (piece_white and (row == 6)) or ((not piece_white) and (row == 1)):
                for promo in ("Q", "R", "N", "B"):
                    yield Move(piece_pos, target_square_pos, promo)
            # nomral move
            else:
                yield Move(piece_pos, target_square_pos, "")
        # enpassant
        if pos.enpassant_square in captures:
            yield Move(piece_pos, pos.enpassant_square, "")

    # sliding pieces
    elif piece_type in ("R", "B", "Q"):
        for move in PIECE_MOVES[piece_type]:
            # check the first move in that direction
            target_square_pos = piece_pos + move
            target_square_str = pos.board[target_square_pos]
            while target_square_str == ".":
                # if the previous move was valid, add it to the list
                yield Move(piece_pos, target_square_pos, "")
                # generate the next move
                target_square_pos += move
                target_square_str = pos.board[target_square_pos]
            if takes(target_square_str):
                yield Move(piece_pos, target_square_pos, "")


def gen_legal_moves(pos: Position) -> Iterator[Move]:
    """Generates legal moves.

    Parameters
    ----------
    pos : Position

    Returns
    -------
    list[Move]

    """
    for i, p in enumerate(pos.board):
        move_gen = gen_pseudolegal_moves(i, pos)
        if p not in (".", "#", "\n"):
            if p.isupper() and (pos.player == "w"):
                for move in move_gen:
                    new_pos = make_move(move, pos)
                    if new_pos and not is_square_attacked_by_black(
                        new_pos.board.find("K"), new_pos.board
                    ):
                        yield move
            elif p.islower() and (pos.player == "b"):
                for move in move_gen:
                    new_pos = make_move(move, pos)
                    if new_pos and not is_square_attacked_by_white(
                        new_pos.board.find("k"), new_pos.board
                    ):
                        yield move


# The functions below check if a square is attacked by an piece of a specified color.
def is_square_attacked_by_black(square_idx, board) -> bool:
    """Checks if a square is attacked by black"""
    for piece, moves in PIECE_MOVES.items():
        # kings and knigts
        if piece in ("K", "N"):
            for move in moves:
                if board[square_idx - move] == piece.lower():
                    return True
        # pawns
        elif piece == "P":
            base_move = S
            if board[square_idx - base_move - W] == "p":
                return True
            elif board[square_idx - base_move - E] == "p":
                return True
        # sliding pieces (queen, rook, bishop)
        else:
            for move in moves:
                target_square_idx = square_idx - move
                target_square = board[target_square_idx]
                while target_square == ".":
                    target_square_idx -= move
                    target_square = board[target_square_idx]
                if target_square == piece.lower():
                    return True
    return False


def is_square_attacked_by_white(square_idx, board) -> bool:
    """Checks if a square is attacked by white"""
    for piece, moves in PIECE_MOVES.items():
        # kings and knigts
        if piece in ("K", "N"):
            for move in moves:
                if board[square_idx - move] == piece.upper():
                    return True
        # pawns
        elif piece == "P":
            base_move = N
            if board[square_idx - base_move - W] == "P":
                return True
            elif board[square_idx - base_move - E] == "P":
                return True
        # sliding pieces (queen, rook, bishop)
        else:
            for move in moves:
                target_square_idx = square_idx - move
                target_square = board[target_square_idx]
                while target_square == ".":
                    target_square_idx -= move
                    target_square = board[target_square_idx]
                if target_square == piece.upper():
                    return True
    return False


if __name__ == "__main__":
    # print the board from whites perspective from a FEN string
    parser = argparse.ArgumentParser()
    parser.add_argument("--fen", type=str, default=STARTING_FEN, required=False)
    args = parser.parse_args()
    fen = args.fen

    pos = fen_to_position_repr(fen)
    board = pos.board

    # This will "listen" to stdin and will execute commands based on the key words in
    # the input.
    for line in fileinput.input("-"):
        if line.strip() == "exit":
            break

        elif line.strip() == "showboard":
            print(format_board(board), flush=True)

        elif line.strip().split()[0] == "showpiecemoves":
            focus_square = line.strip().split()[1]
            row, col = int(focus_square[1]) - 1, ord(focus_square[0]) - 97
            move_squares = [
                get_square_coordinates(move.target)
                for move in gen_pseudolegal_moves(
                    get_square_index(row=row, col=col), pos=pos
                )
            ]
            print(
                format_board(
                    board=board, move_squares=move_squares, focus_square=(row, col)
                ),
                flush=True,
            )

        elif line.strip().split()[0] == "makemove":
            # Only accept long algebraic notation moves
            uci_str = line.strip().split()[1]
            if not pos:
                raise ValueError("Position should be set before making a move")
            promotion = "" if len(uci_str) < 5 else uci_str[4]
            if promotion not in ("Q", "R", "B", "N", ""):
                raise ValueError("Invalid promotion character {promotion}")
            source_str = uci_str[:2]
            target_str = uci_str[2:]
            s_row, s_col = int(source_str[1]) - 1, ord(source_str[0]) - 97
            t_row, t_col = int(target_str[1]) - 1, ord(target_str[0]) - 97
            source = get_square_index(row=s_row, col=s_col)
            target = get_square_index(row=t_row, col=t_col)
            print(f"makemove: {source_str} -> {target_str} i.e. {source} -> {target}")
            # TODO: check if the move is legal
            move = Move(source=source, target=target, promotion=promotion)
            new_pos = make_move(move, pos)
            if new_pos:
                pos = new_pos
                print(format_board(board=pos.board), flush=True)
            else:
                print("The move was invalid, try again, position has not changed")

        elif line.strip().split()[0] == "showlegalmoves":
            legal_moves = list(gen_legal_moves(pos=pos))
            print(f"There are {len(legal_moves)} possible moves at this position.\n")
            for move in legal_moves:
                _pos = make_move(move, pos)
                if _pos:
                    print(format_board(board=_pos.board), flush=True)
                else:
                    print("Something seriously wrong happened here")

        elif line.strip().split()[0] == "set_position":
            fen = " ".join(line.strip().split()[1:])
            pos = fen_to_position_repr(fen)
            board = pos.board
            print(format_board(board), flush=True)

        elif line.strip().split()[0] == "attacked_by_black":
            focus_square = line.strip().split()[1]
            row, col = int(focus_square[1]) - 1, ord(focus_square[0]) - 97
            attacked = is_square_attacked_by_black(
                square_idx=get_square_index(row, col), board=board
            )
            print(format_board(board=board, focus_square=(row, col)))
            print(f"Square attacked by black: {attacked}")

        elif line.strip().split()[0] == "attacked_by_white":
            focus_square = line.strip().split()[1]
            row, col = int(focus_square[1]) - 1, ord(focus_square[0]) - 97
            attacked = is_square_attacked_by_white(
                square_idx=get_square_index(row, col), board=board
            )
            print(format_board(board=board, focus_square=(row, col)))
            print(f"Square attacked by white: {attacked}")
        else:
            print("ERROR: command not supported")
