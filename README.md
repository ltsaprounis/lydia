# lydia
A chess engine implemented in python.

Why call it lydia? Long story, but to make a long story short, it's named after my niece who
used to play chess.

This is a **non-AI coding project**. As a professional, the responsible thing to do is using
the best tool for the job, and coding agents beat me armed with all my neovim pluggins any
day of the week, but as we code less and less for our jobs, I found myself missing it.
Vibe-coding pet-projects doesn't seem to fill in that gap so here I am coding a bad chess
engine by hand pretending it's still 2021.

## How to play
The ambition is that the engine will support the
[UCI standard](https://en.wikipedia.org/wiki/Universal_Chess_Interface).

You will also be able to play with a fancy CLI. Just zooom in a lot in your terminal.  
![cli image](./images/board_cli.png)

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

