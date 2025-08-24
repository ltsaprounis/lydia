# lydia
A chess engine implemented in python.

Why call it lydia? Long story, but to make a long story short, it's named after my niece who
used to play chess.

## How to play
The ambition is that the engine will support the
[UCI standard](https://en.wikipedia.org/wiki/Universal_Chess_Interface).

You will also be able to play a fancy CLI. Just zooom in a lot in your terminal.  
![cli image](./images/board_cli.png)

## Board representation
Inspired by [sunfish](https://github.com/thomasahle/sunfish), I'm using a 12*10
string for the board representation.
 * `.` represents a blank square
 * `#` and `\n` represent an out of bounds square (see
 [mailbox](https://www.chessprogramming.org/Mailbox) board representation).
 * similar to [FEN](https://en.wikipedia.org/wiki/Forsyth%E2%80%93Edwards_Notation)
 notation lower case `p, r, n, b, k, q` represent black's pieces and upper case
 `P, R, N, B, K, Q` represent white's pieces.


