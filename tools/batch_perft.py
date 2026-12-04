"""Parses the perft input from https://github.com/AndyGrant/Ethereal/blob/master/src/perft/standard.epd"""

import argparse
import json
import logging
import signal
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Literal

import pandas as pd
from matplotlib import pyplot as plt
from tqdm import tqdm

from lydia.main import fen_to_position_repr
from tools.perft import perft

RUN_DIRECTORY_PARENT = Path(__file__).parent.joinpath("batch_perft_runs")
DEFAULT_INPUT_FILE_PATH = Path(__file__).parent.parent.joinpath(
    Path("data/perft_data/standard.epd")
)
DEFAULT_TIME_PER_TEST_SEC = 60
# after x number of timeouts we break
DEFAULT_TIMEOUT_BUDGET = 2

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
plt.set_loglevel(level="WARNING")

# Note: last run got up to 750 (of 759) cases and all of them were correct.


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
    """Parses the perft file"""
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
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--time_per_test_sec",
        type=int,
        required=False,
        default=DEFAULT_TIME_PER_TEST_SEC,
    )
    parser.add_argument(
        "--timeout_budget", type=int, required=False, default=DEFAULT_TIMEOUT_BUDGET
    )
    parser.add_argument(
        "--input_file_path", type=str, required=False, default=DEFAULT_INPUT_FILE_PATH
    )
    args = parser.parse_args()

    timeout_budget = args.timeout_budget
    time_per_test_sec = args.time_per_test_sec
    input_file_path = args.input_file_path

    cases = parse_file(input_file_path)

    success_counter = 0
    failure_counter = 0
    # after x timeouts we stop completely, since the nodes are increasing after each
    # entry, the next nodes are even more likely to timeout.
    timeout_attempts_remaining = timeout_budget
    counter = 0
    status_type = Literal["success", "failure", "timeout"]
    entries: list[
        tuple[int | None, int | None, int | None, status_type, float | None, str | None]
    ] = []

    try:
        d = None
        n = None
        pn = None
        t = None
        status = None
        for fen, d, n in tqdm(cases):
            try:
                with timeout(seconds=time_per_test_sec):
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
                timeout_attempts_remaining -= 1
                status = "timeout"
            entries.append(
                (n, pn, d, status, t.duration if t is not None else None, fen)
            )
            if timeout_attempts_remaining == 0:
                break
        if timeout_attempts_remaining == 0:
            print(
                f"Stopping after {timeout_budget} timeouts (timeout limit set to"
                f" {time_per_test_sec}) after {counter} iterations."
                f" Latest iteration that timed-out had {n} nodes at depth {d}."
            )
    finally:
        # In case of KeyboardInterupt.
        print(
            f"success: {success_counter} / {counter}\nfailure: {failure_counter} / {counter}"
        )

        # store the run artefacts
        if len(entries) > 0:
            run_dir = RUN_DIRECTORY_PARENT.joinpath(
                datetime.now().strftime(format="%Y%m%d-%H%M%S")
                + "_"
                + str(uuid.uuid1())
            )
            # check if the run parent dir exists otherwise make it
            if not RUN_DIRECTORY_PARENT.is_dir():
                RUN_DIRECTORY_PARENT.mkdir()
            run_dir.mkdir()
            run_manifest = {
                "input_file_path": str(input_file_path),
                "time_per_test_sec": time_per_test_sec,
                "timeout_budget": timeout_budget,
                "run_datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            run_dir.joinpath("manifest.json").write_text(
                json.dumps(run_manifest, indent=2)
            )
            df = pd.DataFrame(
                data=entries,
                columns=[
                    "reference_nodes",
                    "engine_nodes_reached",
                    "depth",
                    "test_status",
                    "test_duration",
                    "fen",
                ],
            )
            mask = df["test_status"] == "success"
            plt.scatter(df[mask]["engine_nodes_reached"], df[mask]["test_duration"])
            plt.xlabel("nodes reached")
            plt.ylabel("time (sec)")
            plt.title("Perft test: time for nodes reached")
            plt.savefig(run_dir.joinpath("duration_per_node_num.png"))
            plt.show()
            df.to_csv(run_dir.joinpath("batch_perft_results.csv"))
