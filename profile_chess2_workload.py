"""Profile a repeatable move-generation workload from the Chess2 module."""

from __future__ import annotations

import argparse
import cProfile
import pstats
import time
import tracemalloc
from pathlib import Path

from chess2.moves import get_piece_moves


def make_initial_position() -> list[list[str]]:
    return [
        list("rnbqkbnr"),
        list("pppppppp"),
        list("        "),
        list("        "),
        list("        "),
        list("        "),
        list("PPPPPPPP"),
        list("RNBQKBNR"),
    ]


def make_sparse_position() -> list[list[str]]:
    board = [[" "] * 8 for _ in range(8)]
    pieces = {
        (0, 0): "r",
        (0, 4): "k",
        (0, 7): "r",
        (1, 1): "p",
        (1, 6): "p",
        (2, 2): "n",
        (5, 5): "N",
        (6, 1): "P",
        (6, 6): "P",
        (7, 0): "R",
        (7, 4): "K",
        (7, 7): "R",
    }
    for (row, column), piece in pieces.items():
        board[row][column] = piece
    return board


def run_workload(repetitions: int) -> tuple[int, int, int]:
    positions = (make_initial_position(), make_sparse_position())
    calls = 0
    generated_moves = 0
    checksum = 0

    for _ in range(repetitions):
        for board in positions:
            for row in range(8):
                for column in range(8):
                    if board[row][column] == " ":
                        continue
                    moves = get_piece_moves(row, column, board)
                    calls += 1
                    generated_moves += len(moves)
                    checksum = (checksum * 31 + len(moves) + row * 8 + column) & 0xFFFFFFFF

    return calls, generated_moves, checksum


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repetitions", type=int, default=5000)
    parser.add_argument(
        "--profile-output",
        type=Path,
        default=Path("chess2_profile.out"),
        help="cProfile output file (default: chess2_profile.out)",
    )
    args = parser.parse_args()
    if args.repetitions < 1:
        parser.error("--repetitions must be greater than zero")
    return args


def main() -> None:
    args = parse_args()
    profiler = cProfile.Profile()
    tracemalloc.start()
    wall_start = time.perf_counter()
    cpu_start = time.process_time()

    profiler.enable()
    calls, generated_moves, checksum = run_workload(args.repetitions)
    profiler.disable()

    cpu_seconds = time.process_time() - cpu_start
    wall_seconds = time.perf_counter() - wall_start
    _, peak_python_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    args.profile_output.parent.mkdir(parents=True, exist_ok=True)
    profiler.dump_stats(str(args.profile_output))

    print(f"Repetitions per position pair: {args.repetitions}")
    print(f"get_piece_moves calls: {calls}")
    print(f"Pseudo-legal moves generated: {generated_moves}")
    print(f"Workload checksum: {checksum:08x}")
    print(f"Wall time: {wall_seconds:.6f} s")
    print(f"Process CPU time: {cpu_seconds:.6f} s")
    print(f"Peak traced Python memory: {peak_python_bytes} bytes")
    print(f"cProfile data: {args.profile_output.resolve()}")
    print("\nTop functions by cumulative time:")
    pstats.Stats(profiler).sort_stats("cumulative").print_stats(12)


if __name__ == "__main__":
    main()
