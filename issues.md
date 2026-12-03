# Issues Log

## Move generation issues
After fixing issue 11, move generation seems to work!

### [FIXED] 11. Issue in custom position perft

Position from https://www.chessprogramming.net/perfect-perft/

8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -; perft 7 = 178633661 and I get 178607393.

```
(lydia) ➜  lydia git:(main) uv run tools/perft.py --fen "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -" --depth 7
INFO:root:perft completed, n=178,607,393, duration 1553.834961417 sec
Perft result: 178,607,393
> reference is  178,633,661, diff is  26,268
> Duration: 1553834961417 nanoseconds (1553.834961417 seconds)
> Divide:
    e2e3: 11,424,874 (reference  11,427,551, diff is  2,677)
        > FEN: 8/2p5/3p4/KP5r/1R3p1k/4P3/6P1/8 b - - 0 1
    g2g4: 13,634,647 (reference  13,629,805, diff is -4,842)
        > FEN: 8/2p5/3p4/KP5r/1R3pPk/8/4P3/8 b - - 0 1
    b4e4: 14,178,948 (reference  14,187,097, diff is  8,149)
        > FEN: 8/2p5/3p4/KP5r/4Rp1k/8/4P1P1/8 b - - 1 1
    b4c4: 17,391,533 (reference  17,400,108, diff is  8,575)
        > FEN: 8/2p5/3p4/KP5r/2R2p1k/8/4P1P1/8 b - - 1 1
    b4b3: 15,485,741 (reference  15,482,610, diff is -3,131)
        > FEN: 8/2p5/3p4/KP5r/5p1k/1R6/4P1P1/8 b - - 1 1
    b4a4: 11,988,400 (reference  11,996,400, diff is  8,000)
        > FEN: 8/2p5/3p4/KP5r/R4p1k/8/4P1P1/8 b - - 1 1
    a5a4: 14,136,466 (reference  14,139,786, diff is  3,320)
        > FEN: 8/2p5/3p4/1P5r/KR3p1k/8/4P1P1/8 b - - 1 1
    b4b2: 12,757,274 (reference  12,755,330, diff is -1,944)
        > FEN: 8/2p5/3p4/KP5r/5p1k/8/1R2P1P1/8 b - - 1 1
    e2e4: 8,859,027 (reference  8,853,383, diff is -5,644)
        > FEN: 8/2p5/3p4/KP5r/1R2Pp1k/8/6P1/8 b - - 0 1
    a5a6: 16,020,398 (reference  16,022,983, diff is  2,585)
        > FEN: 8/2p5/K2p4/1P5r/1R3p1k/8/4P1P1/8 b - - 1 1
    b4f4: 3,068,681 (reference  3,069,955, diff is  1,274)
        > FEN: 8/2p5/3p4/KP5r/5R1k/8/4P1P1/8 b - - 0 1
    b4d4: 15,987,794 (reference  15,996,777, diff is  8,983)
        > FEN: 8/2p5/3p4/KP5r/3R1p1k/8/4P1P1/8 b - - 1 1
    b4b1: 19,484,235 (reference  19,481,757, diff is -2,478)
        > FEN: 8/2p5/3p4/KP5r/5p1k/8/4P1P1/1R6 b - - 1 1
    g2g3: 4,189,375 (reference  4,190,119, diff is  744)
        > FEN: 8/2p5/3p4/KP5r/1R3p1k/6P1/4P3/8 b - - 0 1
```

**Deepdives**

One issue seems to be that en-passanting your way out of a check is not available as a move.
![why you no enpassant?](./images/move-gen-issue-11.png)

The issue seems to be in the make_move in pawns, line 370. (that was not it)

The real issue is that in make move we check if the king is attacked after the basic move before
the pawn moves! 

After fixing this issue perft now fails in the opposite direction. It allows more moves
than the reference.

```
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - -" --depth 7
INFO:root:perft completed, n=178,682,932, duration 1552.69257425 sec
Perft result: 178,682,932
> reference is  178,633,661, diff is -49,271
> Duration: 1552692574250 nanoseconds (1552.69257425 seconds)
> Divide:
    b4b1: 19,494,948 (reference  19,481,757, diff is -13,191)
        > FEN: 8/2p5/3p4/KP5r/5p1k/8/4P1P1/1R6 b - - 1 1
    g2g4: 13,636,227 (reference  13,629,805, diff is -6,422)
        > FEN: 8/2p5/3p4/KP5r/1R3pPk/8/4P3/8 b - - 0 1
    b4b2: 12,765,243 (reference  12,755,330, diff is -9,913)
        > FEN: 8/2p5/3p4/KP5r/5p1k/8/1R2P1P1/8 b - - 1 1
    e2e4: 8,861,067 (reference  8,853,383, diff is -7,684)
        > FEN: 8/2p5/3p4/KP5r/1R2Pp1k/8/6P1/8 b - - 0 1
    b4b3: 15,494,671 (reference  15,482,610, diff is -12,061)
        > FEN: 8/2p5/3p4/KP5r/5p1k/1R6/4P1P1/8 b - - 1 1
```

The issue is that in black pawns promote to white pieces...

![pawn was a double agent](./images/move-gen-issue-11-pawn-promo-white.png)

```
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "8/2p5/K2p4/1P5r/7k/3R4/4P1p1/8 b - - 1 3" --depth 2
INFO:root:perft completed, n=368, duration 0.003447167 sec
Perft result: 368
> reference is  322, diff is -46
> Duration: 3447167 nanoseconds (0.003447167 seconds)
> Divide:
    g2g1r: 32 (reference  18, diff is -14)
        > FEN: 8/2p5/K2p4/1P5r/7k/3R4/4P3/6r1 w - - 0 4
    g2g1n: 20 (reference  18, diff is -2)
        > FEN: 8/2p5/K2p4/1P5r/7k/3R4/4P3/6n1 w - - 0 4
    g2g1q: 39 (reference  17, diff is -22)
        > FEN: 8/2p5/K2p4/1P5r/7k/3R4/4P3/6q1 w - - 0 4
    g2g1b: 25 (reference  17, diff is -8)
        > FEN: 8/2p5/K2p4/1P5r/7k/3R4/4P3/6b1 w - - 0 4
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "8/2p5/K2p4/1P5r/7k/3R4/4P3/6q1 w - - 0 4" --depth 1
INFO:root:perft completed, n=17, duration 0.000176875 sec
Perft result: 17
```

Also note that UCI accepts lowercase only for promtions so that's something to fix in
general.

### [FIXED] 10. Issue in custom position perft

Position from https://www.chessprogramming.net/perfect-perft/

```
➜  lydia git:(main) uv run tools/perft.py --fen "r3k2r/1b4bq/8/8/8/8/7B/R3K2R w KQkq - 0 1" --depth 4
INFO:root:perft completed, n=1,201,196, duration 9.734032541 sec
Perft result: 1,201,196
> reference is  1,274,206, diff is  73,010
> Duration: 9734032541 nanoseconds (9.734032541 seconds)
> Divide:
    a1a5: 45,498 (reference  47,033, diff is  1,535)
        > FEN: r3k2r/1b4bq/8/R7/8/8/7B/4K2R b Kkq - 1 1
    h2c7: 58,656 (reference  60,199, diff is  1,543)
        > FEN: r3k2r/1bB3bq/8/8/8/8/8/R3K2R b KQkq - 1 1
    e1d2: 52,679 (reference  53,401, diff is  722)
        > FEN: r3k2r/1b4bq/8/8/8/8/3K3B/R6R b kq - 1 1
    a1a4: 47,605 (reference  49,150, diff is  1,545)
        > FEN: r3k2r/1b4bq/8/8/R7/8/7B/4K2R b Kkq - 1 1
    e1f2: 53,693 (reference  55,433, diff is  1,740)
        > FEN: r3k2r/1b4bq/8/8/8/8/5K1B/R6R b kq - 1 1
    h2d6: 57,768 (reference  61,097, diff is  3,329)
        > FEN: r3k2r/1b4bq/3B4/8/8/8/8/R3K2R b KQkq - 1 1
    a1d1: 42,124 (reference  42,247, diff is  123)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/3RK2R b Kkq - 1 1
    h1g1: 54,361 (reference  55,938, diff is  1,577)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/R3K1R1 b Qkq - 1 1
    e1c1: Move in reference but not in result divide
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/2KR3R b kq - 1 1
    e1e2: 56,149 (reference  57,805, diff is  1,656)
        > FEN: r3k2r/1b4bq/8/8/8/8/4K2B/R6R b kq - 1 1
    h2g1: 52,345 (reference  55,333, diff is  2,988)
        > FEN: r3k2r/1b4bq/8/8/8/8/8/R3K1BR b KQkq - 1 1
    a1a6: 43,203 (reference  44,730, diff is  1,527)
        > FEN: r3k2r/1b4bq/R7/8/8/8/7B/4K2R b Kkq - 1 1
    a1b1: 46,644 (reference  47,958, diff is  1,314)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/1R2K2R b Kkq - 1 1
    a1a7: 34,463 (reference  35,744, diff is  1,281)
        > FEN: r3k2r/Rb4bq/8/8/8/8/7B/4K2R b Kkq - 1 1
    a1a2: 48,827 (reference  50,325, diff is  1,498)
        > FEN: r3k2r/1b4bq/8/8/8/8/R6B/4K2R b Kkq - 1 1
    h2e5: 56,150 (reference  59,135, diff is  2,985)
        > FEN: r3k2r/1b4bq/8/4B3/8/8/8/R3K2R b KQkq - 1 1
    e1f1: 37,820 (reference  39,070, diff is  1,250)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/R4K1R b kq - 1 1
    h1f1: 48,988 (reference  50,602, diff is  1,614)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/R3KR2 b Qkq - 1 1
    h2g3: 59,435 (reference  62,626, diff is  3,191)
        > FEN: r3k2r/1b4bq/8/8/8/6B1/8/R3K2R b KQkq - 1 1
    e1d1: 39,430 (reference  39,985, diff is  555)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/R2K3R b kq - 1 1
    a1a8: 4,427
        > FEN: R3k2r/1b4bq/8/8/8/8/7B/4K2R b Kk - 0 1
    h2f4: 65,635 (reference  69,053, diff is  3,418)
        > FEN: r3k2r/1b4bq/8/8/5B2/8/8/R3K2R b KQkq - 1 1
    a1c1: 47,477 (reference  47,557, diff is  80)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/2R1K2R b Kkq - 1 1
    e1g1: 45,276 (reference  46,811, diff is  1,535)
        > FEN: r3k2r/1b4bq/8/8/8/8/7B/R4RK1 b kq - 1 1
    h2b8: 53,264 (reference  54,752, diff is  1,488)
        > FEN: rB2k2r/1b4bq/8/8/8/8/8/R3K2R b KQkq - 1 1
    a1a3: 49,279 (reference  50,836, diff is  1,557)
        > FEN: r3k2r/1b4bq/8/8/8/R7/7B/4K2R b Kkq - 1 1
```

**Deepdives**

```
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "r3k2r/1b4b1/8/5q2/8/8/8/R3K1BR w KQkq - 2 2" --depth 2
INFO:root:perft completed, n=1,601, duration 0.0157715 sec
Perft result: 1,601
> reference is  1,687, diff is  86
> Duration: 15771500 nanoseconds (0.0157715 seconds)
> Divide:
    ...
    e1c1: Move in reference but not in result divide
        > FEN: r3k2r/1b4b1/8/5q2/8/8/8/2KR2BR b kq - 3 2
    ...
```

My engine is not showing e1c1 as a legal move from that position, so it's not an issue
with a missmatch in the update of castling rights.

The issue was an elif in the castling rights instead of if so when both K and Q were
available, Q was skipped.

### [FIXED] 9. Issue in custom position perft

Position from https://www.chessprogramming.net/perfect-perft/

`uv run tools/perft.py --fen "1k6/1b6/8/8/7R/8/8/4K2R b K - 0 1" --depth 5`
```
Perft result: 1,022,040
> reference is  1,063,513, diff is  41,473
> Duration: 8929221584 nanoseconds (8.929221584 seconds)
> Divide:
    b8a8: 51,185 (reference  54,505, diff is  3,320)
        > FEN: k7/1b6/8/8/7R/8/8/4K2R w K - 1 2
    b7h1: 41,555
        > FEN: 1k6/8/8/8/7R/8/8/4K2b w - - 0 2
    b8a7: 75,950 (reference  80,992, diff is  5,042)
        > FEN: 8/kb6/8/8/7R/8/8/4K2R w K - 1 2
    b7a6: 58,037 (reference  57,850, diff is -187)
        > FEN: 1k6/8/b7/8/7R/8/8/4K2R w K - 1 2
    b7c8: 76,348 (reference  67,015, diff is -9,333)
        > FEN: 1kb5/8/8/8/7R/8/8/4K2R w K - 1 2
    b7c6: 101,207 (reference  107,267, diff is  6,060)
        > FEN: 1k6/8/2b5/8/7R/8/8/4K2R w K - 1 2
    b7d5: 118,804 (reference  125,371, diff is  6,567)
        > FEN: 1k6/8/8/3b4/7R/8/8/4K2R w K - 1 2
    b7f3: 84,053 (reference  90,001, diff is  5,948)
        > FEN: 1k6/8/8/8/7R/5b2/8/4K2R w K - 1 2
    b7g2: 76,652 (reference  77,566, diff is  914)
        > FEN: 1k6/8/8/8/7R/8/6b1/4K2R w K - 1 2
    b7e4: 91,971 (reference  98,364, diff is  6,393)
        > FEN: 1k6/8/8/8/4b2R/8/8/4K2R w K - 1 2
    b8c7: 108,428 (reference  115,488, diff is  7,060)
        > FEN: 8/1bk5/8/8/7R/8/8/4K2R w K - 1 2
    b7a8: 63,558 (reference  67,938, diff is  4,380)
        > FEN: bk6/8/8/8/7R/8/8/4K2R w K - 1 2
    b8c8: 74,292 (reference  79,601, diff is  5,309)
        > FEN: 2k5/1b6/8/8/7R/8/8/4K2R w K - 1 2
```

**Deepdives**

Castling is allowed in this postion but my move gen is not allowing it.

`uv run tools/perft.py --fen "k7/8/8/8/4b3/8/8/4K2R w K - 0 3" --depth 2`
```
INFO:root:perft completed, n=195, duration 0.001860708 sec
Perft result: 195
> reference is  210, diff is  15
> Duration: 1860708 nanoseconds (0.001860708 seconds)
> Divide:
    h1f1: 15
        > FEN: k7/8/8/8/4b3/8/8/4KR2 b - - 1 3
    h1g1: 15
        > FEN: k7/8/8/8/4b3/8/8/4K1R1 b - - 1 3
    h1h2: 15
        > FEN: k7/8/8/8/4b3/8/7R/4K3 b - - 1 3
    h1h5: 15
        > FEN: k7/8/8/7R/4b3/8/8/4K3 b - - 1 3
    h1h7: 13
        > FEN: k7/7R/8/8/4b3/8/8/4K3 b - - 1 3
    e1f2: 15
        > FEN: k7/8/8/8/4b3/8/5K2/7R b - - 1 3
    e1g1: Move in reference but not in result divide
        > FEN: k7/8/8/8/4b3/8/8/5RK1 b - - 1 3
    e1d2: 15
        > FEN: k7/8/8/8/4b3/8/3K4/7R b - - 1 3
    h1h8: 2
        > FEN: k6R/8/8/8/4b3/8/8/4K3 b - - 1 3
    e1e2: 15
        > FEN: k7/8/8/8/4b3/8/4K3/7R b - - 1 3
    h1h4: 15
        > FEN: k7/8/8/8/4b2R/8/8/4K3 b - - 1 3
    h1h3: 15
        > FEN: k7/8/8/8/4b3/7R/8/4K3 b - - 1 3
    e1d1: 15
        > FEN: k7/8/8/8/4b3/8/8/3K3R b - - 1 3
    e1f1: 15
        > FEN: k7/8/8/8/4b3/8/8/5K1R b - - 1 3
    h1h6: 15
        > FEN: k7/8/7R/8/4b3/8/8/4K3 b - - 1 3
```

After the fix that I think I did, there's a missmatch between the perft count and the
divide count. This means that somehow the pefrt from the positions after the first move
is made, somehow works.

```zsh
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "k7/1b6/8/8/4R3/8/8/4K2R b K - 2 2" --depth 3
INFO:root:perft completed, n=1,985, duration 0.017952417 sec
Perft result: 1,985
> reference is  1,866, diff is -119
> Duration: 17952417 nanoseconds (0.017952417 seconds)
> Divide:
    b7d5: 354 (reference  330, diff is -24)
        > FEN: k7/8/8/3b4/4R3/8/8/4K2R w K - 3 3
    b7a6: 219
        > FEN: k7/8/b7/8/4R3/8/8/4K2R w K - 3 3
    b7c8: 269 (reference  249, diff is -20)
        > FEN: k1b5/8/8/8/4R3/8/8/4K2R w K - 3 3
    b7c6: 306 (reference  286, diff is -20)
        > FEN: k7/8/2b5/8/4R3/8/8/4K2R w K - 3 3
    a8b8: 307 (reference  287, diff is -20)
        > FEN: 1k6/1b6/8/8/4R3/8/8/4K2R w K - 3 3
    a8a7: 305 (reference  285, diff is -20)
        > FEN: 8/kb6/8/8/4R3/8/8/4K2R w K - 3 3
    b7e4: 225 (reference  210, diff is -15)
        > FEN: k7/8/8/8/4b3/8/8/4K2R w K - 0 3
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "k7/8/8/8/4b3/8/8/4K2R w K - 0 3" --depth 2
INFO:root:perft completed, n=225, duration 0.002199708 sec
WARNING:__main__:perft  225 is not matching divide sum  210
Perft result: 225
> reference is  210, diff is -15
> Duration: 2199708 nanoseconds (0.002199708 seconds)
> Divide:
    e1d1: 15
        > FEN: k7/8/8/8/4b3/8/8/3K3R b - - 1 3
    h1h3: 15
        > FEN: k7/8/8/8/4b3/7R/8/4K3 b - - 1 3
    e1g1: 15
        > FEN: k7/8/8/8/4b3/8/8/5RK1 b - - 1 3
    e1e2: 15
        > FEN: k7/8/8/8/4b3/8/4K3/7R b - - 1 3
    h1h2: 15
        > FEN: k7/8/8/8/4b3/8/7R/4K3 b - - 1 3
    h1h7: 13
        > FEN: k7/7R/8/8/4b3/8/8/4K3 b - - 1 3
    h1h4: 15
        > FEN: k7/8/8/8/4b2R/8/8/4K3 b - - 1 3
    e1f1: 15
        > FEN: k7/8/8/8/4b3/8/8/5K1R b - - 1 3
    e1d2: 15
        > FEN: k7/8/8/8/4b3/8/3K4/7R b - - 1 3
    h1f1: 15
        > FEN: k7/8/8/8/4b3/8/8/4KR2 b - - 1 3
    h1h8: 2
        > FEN: k6R/8/8/8/4b3/8/8/4K3 b - - 1 3
    e1f2: 15
        > FEN: k7/8/8/8/4b3/8/5K2/7R b - - 1 3
    h1g1: 15
        > FEN: k7/8/8/8/4b3/8/8/4K1R1 b - - 1 3
    h1h6: 15
        > FEN: k7/8/7R/8/4b3/8/8/4K3 b - - 1 3
    h1h5: 15
        > FEN: k7/8/8/7R/4b3/8/8/4K3 b - - 1 3
```

Adding some more debugging in perft, I realise now that the same move is generated twice
from a position, hence this explains why the dictionary of div is fine but the sum of
perft is not. The duplicated move in that particular case is `e1g1` white's kingside
castling.

```
uv run tools/perft.py --fen "k7/8/8/8/4b3/8/8/4K2R w K - 0 3" --depth 1
DEBUG:__main__:16 initial moves in perft:
['e1g1', 'e1e2', 'e1f1', 'e1d1', 'e1f2', 'e1d2', 'e1g1', 'h1h2', 'h1h3', 'h1h4', 'h1h5', 'h1h6', 'h1h7', 'h1h8', 'h1g1', 'h1f1']
INFO:root:perft completed, n=16, duration 0.000242958 sec
WARNING:__main__:perft  16 is not matching divide sum  15
Perft result: 16
> reference is  15, diff is -1
```

Somehow the rook is triggering a castling move instead of the king in this case, which makes
little to no sense.

```
➜  lydia git:(main) ✗ uv run tools/perft.py --fen "k7/8/8/8/4b3/8/8/4K2R w K - 0 3" --depth 1
DEBUG:lydia.main:white kingside castling move generated.
DEBUG:lydia.main:legal move gen about to yield e1g1; piece K; pos 95
DEBUG:lydia.main:legal move gen about to yield e1e2; piece K; pos 95
DEBUG:lydia.main:legal move gen about to yield e1f1; piece K; pos 95
DEBUG:lydia.main:legal move gen about to yield e1d1; piece K; pos 95
DEBUG:lydia.main:legal move gen about to yield e1f2; piece K; pos 95
DEBUG:lydia.main:legal move gen about to yield e1d2; piece K; pos 95
DEBUG:lydia.main:white kingside castling move generated.
DEBUG:lydia.main:legal move gen about to yield e1g1; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h2; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h3; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h4; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h5; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h6; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h7; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1h8; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1g1; piece R; pos 98
DEBUG:lydia.main:legal move gen about to yield h1f1; piece R; pos 98
DEBUG:__main__:16 initial moves in perft:
['e1g1', 'e1e2', 'e1f1', 'e1d1', 'e1f2', 'e1d2', 'e1g1', 'h1h2', 'h1h3', 'h1h4', 'h1h5', 'h1h6', 'h1h7', 'h1h8', 'h1g1', 'h1f1']
```

The problem was that I was checking for the castling conditions but not the piece type
so both the rook and the king could trigger a castling move. I'm actually surprised that
this didn't happen in earlier perft tests.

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

