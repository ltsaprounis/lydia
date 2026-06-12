# Issues Log

## Move generation issues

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

