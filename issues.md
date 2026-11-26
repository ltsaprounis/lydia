# Issues Log

## Move generation issues

### 4 Less moves in Perft at depth 5 (depth 4 is fine...)

**To reproduce:** `uv run tools/perft.py --depth 5`
```
Perft result: 4,865,421
> reference is 4865609, diff is 188
> Duration: 33181532666 nanoseconds (33.181532666 seconds)
> Divide:
    b1a3: 198,572
        > FEN: rnbqkbnr/pppppppp/8/8/8/N7/PPPPPPPP/R1BQKBNR b KQkq - 1 1
    e2e3: 402,968 (reference  402,988, diff is  20)
        > FEN: rnbqkbnr/pppppppp/8/8/8/4P3/PPPP1PPP/RNBQKBNR b KQkq - 0 1
    b2b4: 216,145
        > FEN: rnbqkbnr/pppppppp/8/8/1P6/8/P1PPPPPP/RNBQKBNR b KQkq - 0 1
    f2f4: 198,435 (reference  198,473, diff is  38)
        > FEN: rnbqkbnr/pppppppp/8/8/5P2/8/PPPPP1PP/RNBQKBNR b KQkq - 0 1
    b2b3: 215,255
        > FEN: rnbqkbnr/pppppppp/8/8/8/1P6/P1PPPPPP/RNBQKBNR b KQkq - 0 1
    g1f3: 233,491
        > FEN: rnbqkbnr/pppppppp/8/8/8/5N2/PPPPPPPP/RNBQKB1R b KQkq - 1 1
    g2g4: 214,048
        > FEN: rnbqkbnr/pppppppp/8/8/6P1/8/PPPPPP1P/RNBQKBNR b KQkq - 0 1
    e2e4: 405,361 (reference  405,385, diff is  24)
        > FEN: rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1
    a2a3: 181,046
        > FEN: rnbqkbnr/pppppppp/8/8/8/P7/1PPPPPPP/RNBQKBNR b KQkq - 0 1
    d2d3: 328,479 (reference  328,511, diff is  32)
        > FEN: rnbqkbnr/pppppppp/8/8/8/3P4/PPP1PPPP/RNBQKBNR b KQkq - 0 1
    b1c3: 234,656
        > FEN: rnbqkbnr/pppppppp/8/8/8/2N5/PPPPPPPP/R1BQKBNR b KQkq - 1 1
    d2d4: 361,746 (reference  361,790, diff is  44)
        > FEN: rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1
    h2h3: 181,044
        > FEN: rnbqkbnr/pppppppp/8/8/8/7P/PPPPPPP1/RNBQKBNR b KQkq - 0 1
    f2f3: 178,859 (reference  178,889, diff is  30)
        > FEN: rnbqkbnr/pppppppp/8/8/8/5P2/PPPPP1PP/RNBQKBNR b KQkq - 0 1
    g2g3: 217,210
        > FEN: rnbqkbnr/pppppppp/8/8/8/6P1/PPPPPP1P/RNBQKBNR b KQkq - 0 1
    c2c4: 240,082
        > FEN: rnbqkbnr/pppppppp/8/8/2P5/8/PP1PPPPP/RNBQKBNR b KQkq - 0 1
    c2c3: 222,861
        > FEN: rnbqkbnr/pppppppp/8/8/8/2P5/PP1PPPPP/RNBQKBNR b KQkq - 0 1
    g1h3: 198,502
        > FEN: rnbqkbnr/pppppppp/8/8/8/7N/PPPPPPPP/RNBQKB1R b KQkq - 1 1
    h2h4: 218,829
        > FEN: rnbqkbnr/pppppppp/8/8/7P/8/PPPPPPP1/RNBQKBNR b KQkq - 0 1
    a2a4: 217,832
        > FEN: rnbqkbnr/pppppppp/8/8/P7/8/1PPPPPPP/RNBQKBNR b KQkq - 0 1
```

**Deepdive 1:** `uv run tools/perft.py --fen "nbqkbnr/pppppppp/8/8/8/5P2/PPPPP1PP/RNBQKBNR b KQkq - 0 1" --depth 4`
```
Traceback (most recent call last):
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 125, in <module>
    n = perft(pos, depth)
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 52, in perft
    moves = list(gen_legal_moves(pos=pos))
  File "/Users/ltsaprounis/repos/lydia/lydia/main.py", line 550, in gen_legal_moves
    for move in gen_pseudolegal_moves(i, pos):
                ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^
  File "/Users/ltsaprounis/repos/lydia/lydia/main.py", line 423, in gen_pseudolegal_moves
    assert pos.board[25] == "k" and pos.board[28] == "r", (
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Kingside castling issue
```

### 3 [FIXED] Extra moves in Perft at depth 3

Fixed in commit e59c3816b38f2f1dd960431578dc3ffbed0c7696. Had to allow the double square
move for the pawns if the intermediate square is empty too.

**To reproduce:**
1. `uv run python lydia/perft.py --depth 3`

**Output:**
```
Perft result: 8,982
> reference is 8902, diff is -80
> Duration: 62833833 nanoseconds (0.062833833 seconds)
> Divide:
    b2b3: 420
    a2a3: 380
    g1f3: 460 (reference  440, diff is -20)
    h2h4: 420
    e2e4: 600
    g1h3: 420 (reference  400, diff is -20)
    c2c3: 420
    g2g4: 421
    b1c3: 460 (reference  440, diff is -20)
    c2c4: 441
    a2a4: 420
    f2f3: 380
    b2b4: 421
    h2h3: 380
    d2d3: 539
    e2e3: 599
    g2g3: 420
    f2f4: 401
    d2d4: 560
    b1a3: 420 (reference  400, diff is -20)
```

The issue is that when the knight is moved, the pawns are allowed to jump over the knight.
![pawn moves issue](./images/issue-3-move-gen-pawn.png)

The debugging process was done by running the perft test with the python-chess reference
iteratively from each problematic FEN reducing the depth every time. Eventually you end
up with an illegal move in the divide result. 
1. `uv run tools/perft.py --depth 3`
2. `uv run tools/perft.py --fen "rnbqkbnr/pppppppp/8/8/8/7N/PPPPPPPP/RNBQKB1R b KQkq - 1 1" --depth 2`
3. `uv run tools/perft.py --fen "rnbqkb1r/pppppppp/5n2/8/8/7N/PPPPPPPP/RNBQKB1R w KQkq - 2 2" --depth 1`

Output after the third step:
```
Perft result: 21
> reference is 20, diff is -1
> Duration: 160792 nanoseconds (0.000160792 seconds)
> Divide:
    b1a3: 1
        > FEN: rnbqkb1r/pppppppp/5n2/8/8/N6N/PPPPPPPP/R1BQKB1R b KQkq - 3 2
    ...
    g2g4: 1
        > FEN: rnbqkb1r/pppppppp/5n2/8/6P1/7N/PPPPPP1P/RNBQKB1R b KQkq - 0 2
    d2d3: 1
        > FEN: rnbqkb1r/pppppppp/5n2/8/8/3P3N/PPP1PPPP/RNBQKB1R b KQkq - 0 2
    h2h4: Move in result but not in reference divide
        > ILLEGAL MOVE!!!
    f2f4: 1
        > FEN: rnbqkb1r/pppppppp/5n2/8/5P2/7N/PPPPP1PP/RNBQKB1R b KQkq - 0 2
    ...
    a2a3: 1
        > FEN: rnbqkb1r/pppppppp/5n2/8/8/P6N/1PPPPPPP/RNBQKB1R b KQkq - 0 2
```

### 2. [FIXED] Missing ~1000 moves in Perft at depth 3.

**To reproduce:**
1. `uv run python lydia/perft.py --depth 3`

**The issue:**
I was using the pos variable instead of the _pos variable inside the move for loop.

### 1. [FIXED] Missing available moves when the king is in check

In the image below the legal moves move generation is missing 2 additional legal moves.
Namely, blocking with the bishop and blocking with the queen.

![move generation issue 1](./images/move-gen-issue.png)

**To reproduce:**
1. `uv run python lydia/main.py`
2. `showboard`
3. `makemove e2e4`
4. `makemove d7d6`
5. `makemove f1b5`
6. `showlegalmoves`

The interesting issue is that if we start at the same eventual position with a FEN then
all legal moves are shown:
1. `uv run python lydia/main.py --fen "rnbqkbnr/ppp1pppp/3p4/1B6/4P3/8/PPPP1PPP/RNBQK1NR b KQkq - 0 1"`
2. `showlegalmoves`

**The issue:**
had a leftover `board` argument instead of `pos.board` inside a funnction. As a result
it was picking up the board variable from the script scope instead of the function.
Fixed it in commit `5feb4689d21753ce021865cfbaf5374da0520d84`.

