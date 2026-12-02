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

## Credit where it's due

I got the idea for this project after watching the amazing series on developing a chess
engine by [Sebastian Lague](https://youtube.com/playlist?list=PLFt_AvWsXl0cvHyu32ajwh2qU1i6hl77c&si=7-tPKmdEF7NACJDx)

The board representation and move generation are heavily inspired by
[thomasahle/sunfish](https://github.com/thomasahle/sunfish)

I only felt confident on my move generation after running it through the perft data from
[AndyGrant/Ethereal](https://github.com/AndyGrant/Ethereal) (see [data/perft_data](/data/perft_data/README.md))

