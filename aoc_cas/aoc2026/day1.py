# https://adventofcode.com/2026/day/1

from typing import Counter


def part_a(input: str) -> int:
    count = Counter(map(int, input.splitlines()))
    a, b, c = sorted(count.keys(), key=lambda k: count[k])[-3:]
    return a * b * c


def part_b(input: str) -> int:
    count = Counter(map(int, input.splitlines()))
    a, b, c = sorted(count.keys(), key=lambda k: count[k])[:3]
    return a * b * c


if __name__ == "__main__":
    from aoc_cas.util import solve_with_example_input

    solve_with_example_input(year=2026, day=1)
