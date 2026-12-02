"""Parses the perft input from https://github.com/AndyGrant/Ethereal/blob/master/src/perft/standard.epd"""
from pathlib import Path

from tqdm import tqdm

from tools.perft import perft

from lydia.main import fen_to_position_repr

DEFAULT_FILE_PATH = Path(__file__).parent.parent.joinpath(Path("data/perft_data/standard.epd"))
# 10 minutes
DEFAULT_TIME_PER_TEST_SEC = 6000

# last run got up to 750 (of 759) cases and all of them were correct.

#TODO: 
#   - Add a timeout for things that take too long. Consider using the timeout context manager
#     from here:
#     https://github.com/ltsaprounis/coursera-discrete-optimisation/blob/e57e539bb71bec7508498342d42d57de08364f83/week2/utils.py#L206
#   - Store a csv with the times it takes for each position (target nodes, perft result,
#     depth etc.) so that I can plot and benchmark the performance later on. (Will need
#     matplotlib as a dev dependency).
#   - Create a directory with the ethereal data and credit the creator and the GPL licence
#   - Create another test for perft and add the slow instances from the test there and skip
#     it by default. This script will serve as the definitive tool for perft performacne
#     and move-gen validity.

def parse_file(file_path: Path) -> list[tuple[str, int, int]]:
    case_list = []
    with open(file_path, mode="r") as f:
        while line := f.readline():
            line_elements = line.strip().split(";")
            fen = line_elements[0].strip()
            for i in range(1, len(line_elements)):
                el = line_elements[i].strip().split(" ")
                assert len(el) == 2
                d, n = el
                d = int(d[1:])
                n = int(n)
                case_list.append((fen, d, n))
    # sort them based on nodes so that we do the slow ones last.
    case_list.sort(key=lambda x: x[-1])
    return case_list

if __name__ == "__main__":
    cases = parse_file(DEFAULT_FILE_PATH)
    success_counter = 0
    failure_counter = 0
    counter = 0
    try:
        for fen, d, n in tqdm(cases):
            pn = perft(fen_to_position_repr(fen), d)
            counter += 1
            if pn != n:
                print(f"failure:\n > fen: {fen}; depth: {d}")
                failure_counter += 1
            else:
                success_counter += 1
    finally:
        # run it till I'm bored and then get the results.
        print(f"success: {success_counter} / {counter}\nfailure: {failure_counter} / {counter}")

