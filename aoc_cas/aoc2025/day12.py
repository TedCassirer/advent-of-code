# https://adventofcode.com/2025/day/12

import dataclasses


@dataclasses.dataclass(frozen=True, eq=True)
class Piece:
    name: str
    shape: tuple[tuple[int, int], ...]

    @property
    def area(self) -> int:
        return len(self.shape)

    def orientations(self) -> list[tuple[tuple[int, int], ...]]:
        orientations = set()
        for reflection in (1, -1):
            cells = [(y, reflection * x) for y, x in self.shape]
            for _ in range(4):
                # Anchor each orientation at its first filled cell in row order.
                top, left = min(cells)
                orientations.add(tuple(sorted((y - top, x - left) for y, x in cells)))
                cells = [(x, -y) for y, x in cells]
        return sorted(orientations)


@dataclasses.dataclass(frozen=True)
class Region:
    height: int
    width: int
    required_pieces: tuple[int, ...]

    @property
    def area(self) -> int:
        return self.height * self.width

    def __str__(self) -> str:
        return f"{self.height}x{self.width} <{' '.join(str(n) for n in self.required_pieces)}>"


def parse_input(input: str) -> tuple[list[Piece], list[Region]]:
    *piece_section, grid_sections = input.split("\n\n")
    pieces: list[Piece] = []
    for piece_str in piece_section:
        lines = piece_str.splitlines()
        name = lines[0].strip()
        shape: list[tuple[int, int]] = []
        for y, line in enumerate(lines[1:], start=-1):
            for x, char in enumerate(line, start=-1):
                if char == "#":
                    shape.append((y, x))
        pieces.append(Piece(name, tuple(shape)))

    regions: list[Region] = []
    for grid_str in grid_sections.splitlines():
        dim_str, req_str = grid_str.split(": ")
        height_str, width_str = dim_str.split("x")
        height, width = int(height_str), int(width_str)
        required_pieces = tuple(int(n) for n in req_str.split(" "))
        regions.append(Region(height, width, required_pieces))

    return pieces, regions


def can_pack(pieces: list[Piece], region: Region) -> bool:
    # Scan along the shorter dimension to keep the bit masks small.
    width = min(region.height, region.width)
    height = max(region.height, region.width)
    orientations = [piece.orientations() if count else [] for piece, count in zip(pieces, region.required_pieces)]
    placements: list[list[tuple[int, ...]]] = []
    for cell in range(region.area):
        row, column = divmod(cell, width)
        placements.append(
            [
                tuple(
                    sum(1 << (y * width + x) for y, x in shape)
                    for shape in piece_orientations
                    if all(0 <= row + y < height and 0 <= column + x < width for y, x in shape)
                )
                for piece_orientations in orientations
            ]
        )

    pending = [(0, 0, region.required_pieces)]
    seen: set[tuple[int, int, tuple[int, ...]]] = set()
    while pending:
        cell, occupied, remaining = pending.pop()
        if not any(remaining):
            return True

        # Bit zero represents the current cell. Discard cells already covered.
        while occupied & 1:
            cell += 1
            occupied >>= 1
        state = cell, occupied, remaining
        if cell == region.area or state in seen:
            continue
        seen.add(state)

        # Leave the cell empty only if all remaining presents could still fit.
        free_area = region.area - cell - occupied.bit_count()
        required_area = sum(piece.area * count for piece, count in zip(pieces, remaining))
        if free_area > required_area:
            pending.append((cell + 1, occupied >> 1, remaining))

        for index, count in enumerate(remaining):
            if count == 0:
                continue
            fewer = remaining[:index] + (count - 1,) + remaining[index + 1 :]
            for placement in placements[cell][index]:
                if occupied & placement == 0:
                    pending.append((cell + 1, (occupied | placement) >> 1, fewer))

    return False


def part_a(input: str) -> int:
    pieces, regions = parse_input(input)

    ans = 0
    for region in regions:
        lower_bound_piece_area = sum(pieces[i].area * count for i, count in enumerate(region.required_pieces))
        # Filter out regions that definitely can't fit the pieces
        if lower_bound_piece_area > region.area:
            # Can't fit pieces in region
            continue
        # Filter out regions that can safely fit all pieces by assuming all pieces are
        # 3x3 squares
        simplified_region_area = 9 * (region.height // 3) * (region.width // 3)
        upper_bound_piece_area = 9 * sum(region.required_pieces)
        if upper_bound_piece_area <= simplified_region_area:
            ans += 1
            continue

        if can_pack(pieces, region):
            ans += 1

    return ans


def part_b(input: str) -> None:
    pass


if __name__ == "__main__":
    from aoc_cas.util import solve_with_real_input_data

    solve_with_real_input_data(
        year=2025,
        day=12,
    )
