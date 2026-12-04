# NOTES
Notes TODOs, useful resources etc.

## Minimum requirements for a basic chess engine
Below are the minimum requirements for a basic chess engine, summarised from
[chessprogramming.org/Getting_Started](https://chessprogramming.org/Getting_Started):
- [x] **Move generation:** Done, mailbox approach sunfish inspired, is now valid but
    needs optimisation to become faster (and maybe use less memory?).
- [ ] **Position evaluation:** TBD (next in line)
- [ ] **Engine time management:** TBD
- [ ] **Search:** TBD

## TODOs:
- [x] Function that converts a move object to UCI move string and its inverse.
- [ ] Function that converts the board repr to FEN.

## Ideas
- [X] Go for pseudolegal move generation.
- [ ] Check this webpage to compare my perft results. Note, I could do something similar,
even with a search to find the move that causes the diff, comparing to the move generation
of stockfish or [python-chess](https://python-chess.readthedocs.io/en/latest/index.html)
- [ ] use git-worktrees to do SPRT tests based on different tags / commits etc.
- [ ] Reflection test: test that "flipping" the board results in the same move
and positons.
- [ ] Keep count of the attacking pieces for each square, including cases where the
square is occupied by a friendly piece (i.e. that piece is being defended).

## Questions
- [X] Is [unmakemove](https://www.chessprogramming.org/Unmake_Move) necessary, or
is it better to do board state cloning everywhere? (simplicity VS memory efficency
tradeoff). For a sunfish style engine it's not, however for other engines it will be.

## Random Notes and usefull stuff
Below are some commands that are useful for testing and debugging.

Starting at the starting position:  
`uv run python lydia/main.py`

Starting with interesting FEN positions:  - `uv run python lydia/main.py --fen "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1`

Black king in check:
`uv run python lydia/main.py --fen "rnbqkbnr/ppp1pppp/8/1B1p4/4P3/8/PPPP1PPP/RNBQK1NR w KQkq - 0 1"`

Black en-passant gives a check:  
`uv run python lydia/main.py --fen "8/8/1k6/2b5/2pP4/8/5K2/8 b - d3 0 1"`

White en-passant to gives a check:  
`uv run python lydia/main.py --fen "8/5k2/8/2Pp4/2B5/1K6/8/8 w - d6 0 1"`

**Note:** This post in the talks chess forum has some nice FEN postions to test if move
generation works properly:
https://talkchess.com/viewtopic.php?t=47318

`timeit.timeit` from the python standard library is very useful for checking
the time it takes for small isolated functions.

## Move Generation
There are 2 high level groups of move generation methods:
* **legal:** All moves generated are legal (e.g. you don't move a pinned piece) you 
don't get the king in check etc. This approach generates the minimum number of moves to
evaluate but it takes more time, since we need to check the validity of a move thoroughly.
* **pseudolegal:** We generate all possible moves (or a subset) according to the piece 
available squares and then potentially discard them after at a later search depth.

Check this for more info: https://www.chessprogramming.org/Move_Generation

## Board representation
Inspired by [sunfish](https://github.com/thomasahle/sunfish), I'm using a 12*10
string for the board representation.
 * `.` represents a blank square
 * `#` and `\n` represent an out of bounds square (see
 [mailbox](https://www.chessprogramming.org/Mailbox) board representation). It's 
 probably a good idea to change that to only use # and make the checks faster ( ` == ` 
 instead of `is in ("#", "\n")`. I'll do that later.
 * similar to [FEN](https://en.wikipedia.org/wiki/Forsyth%E2%80%93Edwards_Notation)
 notation lower case `p, r, n, b, k, q` represent black's pieces and upper case
 `P, R, N, B, K, Q` represent white's pieces.
 * sunfish has an additional part in the board state, the king passant square that is 
 used to detect if a the king moved through a check after castling. I can either
 implement this, or simply check if the square the king will go through is attacked by
 the opponent before castling. (I think I prefer to check beforehand)

## UCI
The minimum UCI requirements for some popular platforms (mostly SPRT) are:

**GUI to Engine:**
* `go`  
    start calculating on the current position set up with the "position" command.
	There are a number of commands that can follow this command, all will be sent in the same string.
	If one command is not sent its value should be interpreted as it would not influence the search.
	* wtime <x>
		white has x msec left on the clock
	* btime <x>
		black has x msec left on the clock
	* winc <x>
		white increment per move in mseconds if x > 0
	* binc <x>
		black increment per move in mseconds if x > 0
	* movestogo <x>
      there are x moves to the next time control,
		this will only be sent if x > 0,
		if you don't get this and get the wtime and btime it's sudden death
* `uci`  
    tell engine to use the uci (universal chess interface),
	this will be sent once as a first command after program boot
	to tell the engine to switch to uci mode.
	After receiving the uci command the engine must identify itself with the "id" command
	and send the "option" commands to tell the GUI which engine settings the engine supports if any.
	After that the engine should send "uciok" to acknowledge the uci mode.
	If no uciok is sent within a certain time period, the engine task will be killed by the GUI.
* `isready`  
	this is used to synchronize the engine with the GUI. When the GUI has sent a command or
	multiple commands that can take some time to complete,
	this command can be used to wait for the engine to be ready again or
	to ping the engine to find out if it is still alive.
	E.g. this should be sent after setting the path to the tablebases as this can take some time.
	This command is also required once before the engine is asked to do any search
	to wait for the engine to finish initializing.
	This command must always be answered with "readyok" and can be sent also when the engine is calculating
	in which case the engine should also immediately answer with "readyok" without stopping the search.
* `ucinewgame`  
   this is sent to the engine when the next search (started with "position" and "go") will be from
   a different game. This can be a new game the engine should play or a new game it should analyse but
   also the next position from a testsuite with positions only.
   If the GUI hasn't sent a "ucinewgame" before the first "position" command, the engine shouldn't
   expect any further ucinewgame commands as the GUI is probably not supporting the ucinewgame command.
   So the engine should not rely on this command even though all new GUIs should support it.
   As the engine's reaction to "ucinewgame" can take some time the GUI should always send "isready"
   after "ucinewgame" to wait for the engine to finish its operation.

* `position [fen <fenstring> | startpos ]  moves <move1> .... <movei>`  
	set up the position described in fenstring on the internal board and
	play the moves on the internal chess board.
	if the game was played  from the start position the string "startpos" will be sent
	Note: no "new" command is needed. However, if this position is from a different game than
	the last position sent to the engine, the GUI should have sent a "ucinewgame" inbetween.

**Engine to GUI**  
The engine sends commands like `bestmove e4e5`. UCI uses a variant of the long algebraic
notation, where we specify the square where the piece is and the square the piece goes,
if the pawn promotes then another character is added with the piece type we choose to
promote to. Examples:
* (from the starting position) e2 e4: Move the king's pawn to e4
* e1g1: Kingside castle for white
* e1ci: Queenside castle for white
* e8g8: Kingside castle for black
* e8c8: Queenside castle for black
* e7e8q: e pawn promotes to a queen.

For more information check the following:
* minimum UCI requirements:
https://www.chessprogramming.org/Sequential_Probability_Ratio_Test#Minimum_UCI_Requirements
* UCI specification: https://www.shredderchess.com/download.html
* Blog [Writing a universal chess Interface in Java](https://www.andreinc.net/2021/04/22/writing-a-universal-chess-interface-client-in-java)
* For a GUI, I can go for either [Banksia GUI](https://banksiagui.com/download/) or
[Cute Chess](https://cutechess.com/), I think I prefer cutechess.

