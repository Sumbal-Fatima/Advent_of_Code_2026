"""Advent of Code 2026 - Day 9: Peaceful Parlor"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input

EXAMPLE_1 = """\
...#..
......
F...F.
L..7..
......
...#..
"""

EXAMPLE_2 = """\
F-7
|#|
L-J
"""

EXAMPLE_3 = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

# Directions: up, right, down, left as (dr, dc).
DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
OPPOSITE = [2, 3, 0, 1]
# Which of the four directions each shape connects to.
SHAPES = {
    "|": (True, False, True, False),
    "-": (False, True, False, True),
    "F": (False, True, True, False),
    "7": (False, False, True, True),
    "L": (True, True, False, False),
    "J": (True, False, False, True),
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def deduce(text: str) -> list[list[str]]:
    """Constraint propagation: every damaged tile starts with all six shapes
    possible, and a shape is dropped when some side cannot agree with any
    shape still possible for the neighbour on that side (an edge of the
    board or an obstruction never connects). Repeat until nothing changes;
    tiles left with exactly one shape are deduced."""
    grid = [list(line) for line in text.splitlines() if line]
    rows, cols = len(grid), len(grid[0])
    domains = {}
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == ".":
                domains[(r, c)] = set(SHAPES)
            elif ch in SHAPES:
                domains[(r, c)] = {ch}

    def side_options(r, c, d):
        """Set of values (connects or not) the neighbour in direction d
        allows for the shared side."""
        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        dom = domains.get((nr, nc))
        if dom is None:  # off the board or an obstruction
            return {False}
        return {SHAPES[s][OPPOSITE[d]] for s in dom}

    queue = set(domains)
    while queue:
        r, c = queue.pop()
        dom = domains[(r, c)]
        opts = [side_options(r, c, d) for d in range(4)]
        keep = {s for s in dom if all(SHAPES[s][d] in opts[d] for d in range(4))}
        if keep != dom:
            domains[(r, c)] = keep
            for dr, dc in DIRS:
                if (r + dr, c + dc) in domains:
                    queue.add((r + dr, c + dc))

    for (r, c), dom in domains.items():
        if len(dom) == 1:
            grid[r][c] = next(iter(dom))
    return grid


def part1(text: str) -> int:
    grid = deduce(text)
    return sum(
        COST[ch] * (1 + r + 1000 * c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in COST
    )


if __name__ == "__main__":
    assert ["".join(row) for row in deduce(EXAMPLE_1)] == [
        "F-7#F7",
        "L.....",
        "F..JF.",
        "L..7..",
        "F.....",
        "L-J#LJ",
    ]
    assert part1(EXAMPLE_1) == 290521
    assert part1(EXAMPLE_2) == 50104
    assert ["".join(row) for row in deduce(EXAMPLE_3)] == [
        "F7F-.....7",
        "|||F..|L..",
        "..||FJL-..",
        "...LJF-..J",
        "L..7#L..-7",
        "F..JF-.F7|",
        "|F7#L..|||",
        "|||F...JLJ",
        "||||..---7",
        "LJLJL----J",
    ]
    assert part1(EXAMPLE_3) == 1853455

    text = get_input(9)
    print("Part 1:", part1(text))
