"""Constants."""

STARTING_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

STARTING_BOARD = (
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
)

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

