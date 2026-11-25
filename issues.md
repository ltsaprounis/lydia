# Issues Log

## Move generation issues

### 3 Extra moves in Perft at depth 4
**To reproduce:**
1. `uv run python lydia/perft.py --depth 4`

**Output:**
```
Perft result: 200,915
Duration: 1344421958 nanoseconds (1.344421958 seconds)
Divide:
a2a4: 9,412
a2a3: 8,533
b2b4: 9,416
b2b3: 9,429
c2c4: 9,831
c2c3: 9,356
d2d4: 12,563
d2d3: 12,083
e2e4: 13,294
e2e3: 13,268
f2f4: 9,008
f2f3: 8,533
g2g4: 9,412
g2g3: 9,429
h2h4: 9,412
h2h3: 8,533
b1c3: 10,293
b1a3: 9,414
g1h3: 9,410
g1f3: 10,286
```

Expected output would be 197,281 (~4K diff) based on the docs here
https://chessprogramming.org/Perft_Results#initial-position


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

