# Issues Log

## Move generation issues

### [FIXED] 8. Issue with pawn capturing and promoting at the same time. 

Found it in the code while looking to fix issue 7. 

**To reproduce:** `uv run tools/perft.py --fen "3rk3/4P3/8/8/8/8/8/4K3 w - - 0 1"`

### [FIXED] 7. Extra moves in perft depth 6

`uv run tools/perft.py --depth 6`
```
Perft result: 119,060,538
> reference is  119,060,324, diff is -214
> Duration: 849312750625 nanoseconds (849.312750625 seconds)
> Divide:
    b2b3: 5,310,358
        > FEN: rnbqkbnr/pppppppp/8/8/8/1P6/P1PPPPPP/RNBQKBNR b KQkq - 0 1
    b2b4: 5,293,580 (reference  5,293,555, diff is -25)
        > FEN: rnbqkbnr/pppppppp/8/8/1P6/8/P1PPPPPP/RNBQKBNR b KQkq - 0 1
    d2d3: 8,073,082
        > FEN: rnbqkbnr/pppppppp/8/8/8/3P4/PPP1PPPP/RNBQKBNR b KQkq - 0 1
    a2a4: 5,363,574 (reference  5,363,555, diff is -19)
        > FEN: rnbqkbnr/pppppppp/8/8/P7/8/1PPPPPPP/RNBQKBNR b KQkq - 0 1
    g1f3: 5,723,523
        > FEN: rnbqkbnr/pppppppp/8/8/8/5N2/PPPPPPPP/RNBQKB1R b KQkq - 1 1
    a2a3: 4,463,267
        > FEN: rnbqkbnr/pppppppp/8/8/8/P7/1PPPPPPP/RNBQKBNR b KQkq - 0 1
    d2d4: 8,879,595 (reference  8,879,566, diff is -29)
        > FEN: rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1
    c2c3: 5,417,640
        > FEN: rnbqkbnr/pppppppp/8/8/8/2P5/PP1PPPPP/RNBQKBNR b KQkq - 0 1
    e2e3: 9,726,018
        > FEN: rnbqkbnr/pppppppp/8/8/8/4P3/PPPP1PPP/RNBQKBNR b KQkq - 0 1
    h2h4: 5,385,569 (reference  5,385,554, diff is -15)
        > FEN: rnbqkbnr/pppppppp/8/8/7P/8/PPPPPPP1/RNBQKBNR b KQkq - 0 1
    f2f3: 4,404,141
        > FEN: rnbqkbnr/pppppppp/8/8/8/5P2/PPPPP1PP/RNBQKBNR b KQkq - 0 1
    b1a3: 4,856,835
        > FEN: rnbqkbnr/pppppppp/8/8/8/N7/PPPPPPPP/R1BQKBNR b KQkq - 1 1
    g1h3: 4,877,234
        > FEN: rnbqkbnr/pppppppp/8/8/8/7N/PPPPPPPP/RNBQKB1R b KQkq - 1 1
    e2e4: 9,771,661 (reference  9,771,632, diff is -29)
        > FEN: rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1
    b1c3: 5,708,064
        > FEN: rnbqkbnr/pppppppp/8/8/8/2N5/PPPPPPPP/R1BQKBNR b KQkq - 1 1
    g2g4: 5,239,902 (reference  5,239,875, diff is -27)
        > FEN: rnbqkbnr/pppppppp/8/8/6P1/8/PPPPPP1P/RNBQKBNR b KQkq - 0 1
    h2h3: 4,463,070
        > FEN: rnbqkbnr/pppppppp/8/8/8/7P/PPPPPPP1/RNBQKBNR b KQkq - 0 1
    g2g3: 5,346,260
        > FEN: rnbqkbnr/pppppppp/8/8/8/6P1/PPPPPP1P/RNBQKBNR b KQkq - 0 1
    c2c4: 5,866,703 (reference  5,866,666, diff is -37)
        > FEN: rnbqkbnr/pppppppp/8/8/2P5/8/PP1PPPPP/RNBQKBNR b KQkq - 0 1
    f2f4: 4,890,462 (reference  4,890,429, diff is -33)
        > FEN: rnbqkbnr/pppppppp/8/8/5P2/8/PPPPP1PP/RNBQKBNR b KQkq - 0 1
```

**Deepdive:**
Similarly to issue 6, the resulting position after the move is wrong. An enpassant move
doesn't capture the pawn and simply moves in the right square.
`uv run tools/perft.py --fen "rnbqkbnr/ppp2ppp/8/3Pp3/8/8/PP1PPPPP/RNBQKBNR w KQkq e6 0 3" --depth 2`
```
Perft result: 838
> reference is  837, diff is -1
> Duration: 6737708 nanoseconds (0.006737708 seconds)
> Divide:
    e2e3: 38
        > FEN: rnbqkbnr/ppp2ppp/8/3Pp3/8/4P3/PP1P1PPP/RNBQKBNR b KQkq - 0 3
    ...
    d5e6: 38 (reference  37, diff is -1)
        > FEN: rnbqkbnr/ppp2ppp/4P3/8/8/8/PP1PPPPP/RNBQKBNR b KQkq - 0 3
    ...
```

![no capture in enpassant](./images/move-gen-issue-7-en-passant.png)


### 6. [FIXED] Castling rights still there even if the rook is taken

`uv run tools/perft.py --depth 6`
```
Traceback (most recent call last):
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 125, in <module>
    n = perft(pos, depth)
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 55, in perft
    n_moves += perft(_pos, depth - 1) if _pos else 0
               ~~~~~^^^^^^^^^^^^^^^^^
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 55, in perft
    n_moves += perft(_pos, depth - 1) if _pos else 0
               ~~~~~^^^^^^^^^^^^^^^^^
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 55, in perft
    n_moves += perft(_pos, depth - 1) if _pos else 0
               ~~~~~^^^^^^^^^^^^^^^^^
  [Previous line repeated 2 more times]
  File "/Users/ltsaprounis/repos/lydia/tools/perft.py", line 52, in perft
    moves = list(gen_legal_moves(pos=pos))
  File "/Users/ltsaprounis/repos/lydia/lydia/main.py", line 549, in gen_legal_moves
    for move in gen_pseudolegal_moves(i, pos):
                ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^
  File "/Users/ltsaprounis/repos/lydia/lydia/main.py", line 424, in gen_pseudolegal_moves
    assert pos.board[25] == "k" and pos.board[28] == "r", (
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Kingside castling issue
#########
#########
#r.bqkbnB
#pppppp.p
#..n.....
#......p.
#.P......
#........
#P.PPPPPP
#RN.QKBNR
#########
#########
```

Fixed this in make_move, I even had a TODO for it in there, but I forgot about it.

### 5. More moves in Perft of tricky position

Found this position in this gist ->
[chess perft test positions](https://gist.github.com/peterellisjones/8c46c28141c162d1d8a0f0badbc9cff9)
It's the last one in the gist. Some others (not all) that I tried were fine, might be a good
set to create a unit test out of it at some point.


**To reproduce:**
 `uv run tools/perft.py --fen "8/8/2k5/5q2/5n2/8/5K2/8 b - - 0 1" --depth 4`

**Deepdives**
`uv run tools/perft.py --fen "8/8/2k5/5q2/8/8/5Kn1/8 w - - 1 2" --depth 3`
```
Perft result: 868
> reference is  534, diff is -334
> Duration: 9337458 nanoseconds (0.009337458 seconds)
> Divide:
    f2e2: 127
        > FEN: 8/8/2k5/5q2/8/8/4K1n1/8 b - - 2 2
    f2g3: 123
        > FEN: 8/8/2k5/5q2/8/6K1/6n1/8 b - - 2 2
    f2g1: 456 (reference  122, diff is -334)
        > FEN: 8/8/2k5/5q2/8/8/6n1/6K1 b - - 2 2
    f2g2: 162
        > FEN: 8/8/2k5/5q2/8/8/6K1/8 b - - 0 2
```

The strange thing is that feeding the failing position into a new perft gives me the
right reference number back:
`uv run tools/perft.py --fen "8/8/2k5/5q2/8/8/6n1/6K1 b - - 2 2" --depth 2`
```
Perft result: 122
```

My first idea was castling rights but there's no castling rights anyway so it must be
something else.

It was castling rights, but in a very creative way... I made a rook appear out of nowhere
because the king is moving to its castling square FFS.
![oh look a rook!](./images/move-gen-issue-5.png)

The issue was that castling in make_move was only checking the target square of the king
to make the castling move.

### 4. [FIXED] Less moves in Perft at depth 5 (depth 4 is fine...)

Issue found in lydia/main.py `gen_legal_moves`.
```python
if new_pos and not is_square_attacked_by_black(
                        king_pos, new_pos.board
                    ):
    ...
```
The code above does an extra validation which might be redundant to see if the king is
attacked after the move, but is using the position of the king in the old board.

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

**Deepdive:** 
`uv run tools/perft.py --fen "rnbqkbnr/pppppppp/8/8/8/5P2/PPPPP1PP/RNBQKBNR b KQkq - 0 1" --depth 4`

```
uv run tools/perft.py --fen "rnbqkbnr/pppppppp/8/8/8/5P2/PPPPP1PP/RNBQKBNR b KQkq - 0 1" --depth 4
Perft result: 178,859
> reference is  178,889, diff is  30
> Duration: 1178605709 nanoseconds (1.178605709 seconds)
> Divide:
    g8h6: 8,062 (reference  8,064, diff is  2)
        > FEN: rnbqkb1r/pppppppp/7n/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 1 2
    g7g6: 8,504
        > FEN: rnbqkbnr/pppppp1p/6p1/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    f7f5: 8,124
        > FEN: rnbqkbnr/ppppp1pp/8/5p2/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    c7c5: 8,869 (reference  8,871, diff is  2)
        > FEN: rnbqkbnr/pp1ppppp/8/2p5/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    a7a6: 7,697
        > FEN: rnbqkbnr/1ppppppp/p7/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    d7d5: 11,334
        > FEN: rnbqkbnr/ppp1pppp/8/3p4/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    e7e6: 11,623 (reference  11,632, diff is  9)
        > FEN: rnbqkbnr/pppp1ppp/4p3/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    h7h6: 7,697
        > FEN: rnbqkbnr/ppppppp1/7p/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    g8f6: 8,830 (reference  8,834, diff is  4)
        > FEN: rnbqkb1r/pppppppp/5n2/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 1 2
    d7d6: 10,902
        > FEN: rnbqkbnr/ppp1pppp/3p4/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    c7c6: 8,403 (reference  8,407, diff is  4)
        > FEN: rnbqkbnr/pp1ppppp/2p5/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    g7g5: 8,507
        > FEN: rnbqkbnr/pppppp1p/8/6p1/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    f7f6: 7,697
        > FEN: rnbqkbnr/ppppp1pp/5p2/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    h7h5: 8,490
        > FEN: rnbqkbnr/ppppppp1/8/7p/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    b7b5: 8,492
        > FEN: rnbqkbnr/p1pppppp/8/1p6/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    a7a5: 8,490
        > FEN: rnbqkbnr/1ppppppp/8/p7/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    e7e5: 11,670 (reference  11,679, diff is  9)
        > FEN: rnbqkbnr/pppp1ppp/8/4p3/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    b8c6: 8,877
        > FEN: r1bqkbnr/pppppppp/2n5/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 1 2
    b7b6: 8,505
        > FEN: rnbqkbnr/p1pppppp/1p6/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2
    b8a6: 8,086
        > FEN: r1bqkbnr/pppppppp/n7/8/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 1 2
```

Same as issue 3, running perft iteratively in the missmatch positions from divide and 
decreasing the depth each time (something that I can automated at some point and get the
list of problematic positions tbh).
`uv run tools/perft.py --fen "rnbqk1nr/pppp1ppp/8/2b1p3/8/5P2/PPPPPKPP/RNBQ1BNR w kq - 2 3" --depth 1`

```
Perft result: 2
> reference is  4, diff is  2
> Duration: 105167 nanoseconds (0.000105167 seconds)
> Divide:
    f2g3: Move in reference but not in result divide
        > FEN: rnbqk1nr/pppp1ppp/8/2b1p3/8/5PK1/PPPPP1PP/RNBQ1BNR b kq - 3 3
    f2e1: Move in reference but not in result divide
        > FEN: rnbqk1nr/pppp1ppp/8/2b1p3/8/5P2/PPPPP1PP/RNBQKBNR b kq - 3 3
    e2e3: 1
        > FEN: rnbqk1nr/pppp1ppp/8/2b1p3/8/4PP2/PPPP1KPP/RNBQ1BNR b kq - 0 3
    d2d4: 1
        > FEN: rnbqk1nr/pppp1ppp/8/2b1p3/3P4/5P2/PPP1PKPP/RNBQ1BNR b kq - 0 3
```

The issue on the problem above is that the king should be able to move to g3 and e1,
since these are not attacked by any piece from black.

![king move gen](images/issue-4-move-gen.png)

### 3. [FIXED] Extra moves in Perft at depth 3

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

