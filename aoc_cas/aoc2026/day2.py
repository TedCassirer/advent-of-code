# https://adventofcode.com/2026/day/2

from itertools import pairwise

from aoc_cas.util import solve_with_real_input_data


WAYPOINTS = "roygbv"
N = len(WAYPOINTS)


def dist(a: str, b: str) -> int:
    if a == b:
        return N
    return (WAYPOINTS.index(b) - WAYPOINTS.index(a)) % N


def part_a(input: str) -> int | None:
    return sum(dist(a, b) for a, b in pairwise(WAYPOINTS[0] + input))


def part_b(input: str) -> int | None:
    optimal_order = WAYPOINTS[0] + WAYPOINTS[:0:-1]
    longest = "".join(sorted(input, key=lambda c: optimal_order.index(c)))
    return part_a(longest)


if __name__ == "__main__":
    from aoc_cas.util import solve_with_real_input_data

    solve_with_real_input_data(year=2026, day=2)
