# https://adventofcode.com/2026/day/4

from itertools import count, zip_longest, batched


def smallest_batch(line: str) -> int:
    for k in count(1):
        batches = batched(line, k)
        groups = zip_longest(*batches, fillvalue="?")
        group_is_valid = (len(set(group) - {"?"}) <= 1 for group in groups)
        if all(group_is_valid):
            return k
    raise Exception


def part_a(input: str) -> int | None:
    return sum(smallest_batch(line) for line in input.splitlines())


def part_b(input: str) -> int | None:
    return smallest_batch(input.replace("\n", ""))


if __name__ == "__main__":
    from pathlib import Path

    from aoc_cas.util import run_puzzle

    run_puzzle(year=2026, day=4, root=Path(__file__).resolve().parents[2])
