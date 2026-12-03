# https://adventofcode.com/2026/day/3


def part_a(input: str) -> int:
    grid = input.splitlines()
    squares = 0
    seen: set[tuple[int, int]] = set()
    for y2, line in enumerate(grid):
        prevs: list[int] = []
        for x2 in (x for x, c in enumerate(line) if c == "#"):
            for x1 in prevs:
                y1 = y2 - (x2 - x1)
                squares += (y1, x1) in seen and (y1, x2) in seen
            prevs.append(x2)
            seen.add((y2, x2))
    return squares


def part_b(input: str) -> int:
    # [(y1, x1), (y2, x2)],
    # [(y3, x3), (y4, x4)]
    grid = input.splitlines()
    seen: set[tuple[int, int]] = set()
    squares = 0
    for y4, line in enumerate(grid):
        for x4 in (x for x, c in enumerate(line) if c == "#"):
            for y3, x3 in seen:
                if x3 >= x4:
                    continue
                dy = y4 - y3
                dx = x4 - x3

                c1 = (y3 - dx, x3 + dy)
                c2 = (y4 - dx, x4 + dy)
                squares += c1 in seen and c2 in seen
            seen.add((y4, x4))
    return squares


if __name__ == "__main__":
    from pathlib import Path

    from aoc_cas.util import run_puzzle

    run_puzzle(year=2026, day=3, root=Path(__file__).resolve().parents[2])
