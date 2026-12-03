"""Parses the perft input from https://github.com/AndyGrant/Ethereal/blob/master/src/perft/standard.epd"""
import time
from typing import Literal
import signal
from pathlib import Path
import logging

from tqdm import tqdm
import pandas as pd
from matplotlib import pyplot as plt

from tools.perft import perft

from lydia.main import fen_to_position_repr

DEFAULT_FILE_PATH = Path(__file__).parent.parent.joinpath(Path("data/perft_data/standard.epd"))
# 10 minutes
DEFAULT_TIME_PER_TEST_SEC = 60
# after x number of timeouts we break
DEFAULT_TIMEOUT_BUDGET = 2

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
plt.set_loglevel(level="WARNING")

# Note: last run got up to 750 (of 759) cases and all of them were correct.

#TODO: 
#   - Store a csv with the times it takes for each position (target nodes, perft result,
#     depth etc.) so that I can plot and benchmark the performance later on. (Will need
#     matplotlib as a dev dependency).
#   - Add argparse for path, timout_budget, time_per_test etc.

class timer:
    """Context manager for timing stuff"""

    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.end = time.perf_counter()
        self.duration = self.end - self.start


class timeout:
    """Context manager that times out after a given number of seconds.

    Note: It doesn't work on Windows and it's not safe to use in a multithreaded environment.
    """

    def __init__(self, seconds=1, error_message="Timeout"):
        self.seconds = seconds
        self.error_message = error_message

    def handle_timeout(self, signum, frame):
        raise TimeoutError(self.error_message)

    def __enter__(self):
        signal.signal(signal.SIGALRM, self.handle_timeout)
        signal.alarm(self.seconds)

    def __exit__(self, type, value, traceback):
        signal.alarm(0)


def parse_file(file_path: Path) -> list[tuple[str, int, int]]:
    """parses the perft file"""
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
    # after x timouts we stop completely, since the nodes are increasing after each
    # entry, the next nodes are even more likely to timeout.
    timeout_budget = DEFAULT_TIMEOUT_BUDGET
    counter = 0
    status_type = Literal["success", "failure", "timeout"]
    entries: list[tuple[int | None, int | None, int | None, status_type, float | None, str | None]] = []
    try:
        d = None
        n = None
        pn = None
        t = None
        status = None
        for fen, d, n in tqdm(cases):
            try: 
                with timeout(seconds=DEFAULT_TIME_PER_TEST_SEC):
                    with timer() as t:
                        pn = perft(fen_to_position_repr(fen), d)
                        counter += 1
                        if pn != n:
                            print(f"failure:\n > fen: {fen}; depth: {d}")
                            failure_counter += 1
                            status = "failure"
                        else:
                            success_counter += 1
                            status = "success"
            except TimeoutError:
                timeout_budget -= 1
                status = "timeout"
            entries.append(
                (n, pn, d, status, t.duration if t is not None else None, fen)
            )
            if timeout_budget == 0:
                break
        if timeout_budget == 0:
            print(
                f"Stopping after {DEFAULT_TIMEOUT_BUDGET} timeouts (timeout limit set to"
                f" {DEFAULT_TIME_PER_TEST_SEC}) after {counter} iterations."
                f" Latest iteration that timed-out had {n} nodes at depth {d}."
            )
    finally:
        # In case of KeyboardInterupt etc.
        df = pd.DataFrame(
            data=entries,
            columns=[
                "reference_nodes", 
                "engine_nodes_reached",
                "depth",
                "test_status",
                "test_duration",
                "fen"
            ]
        )
        mask = df["test_status"] == "success"
        plt.scatter(df[mask]["engine_nodes_reached"], df[mask]["test_duration"])
        plt.show()
        print(f"success: {success_counter} / {counter}\nfailure: {failure_counter} / {counter}")

