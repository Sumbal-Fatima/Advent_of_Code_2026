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


def print_time(grid: list[list[str]]) -> int:
    return sum(
        COST[ch] * (1 + r + 1000 * c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in COST
    )


def part1(text: str) -> int:
    return print_time(deduce(text))


class Contradiction(Exception):
    pass


def repair(text: str) -> list[list[str]]:
    """Find the single closed loop through every non-obstruction tile.

    Works on the edges between neighbouring tiles (on / off / unknown):
    every tile needs exactly two edges on, and an edge that would close a
    loop before all tiles are in it is forbidden (path endpoints are
    tracked so this check is O(1)). Propagation does most of the work;
    a small depth-first search handles whatever is left."""
    grid = deduce(text)
    rows, cols = len(grid), len(grid[0])
    cells = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] != "#"]
    index = {p: i for i, p in enumerate(cells)}
    n = len(cells)
    edges, incident, edge_of = [], [[] for _ in range(n)], {}
    for i, (r, c) in enumerate(cells):
        for d in (1, 2):  # right and down, so each edge is added once
            j = index.get((r + DIRS[d][0], c + DIRS[d][1]))
            if j is not None:
                e = len(edges)
                edges.append((i, j))
                incident[i].append(e)
                incident[j].append(e)
                edge_of[(i, j)] = edge_of[(j, i)] = e

    state = {
        "edge": [None] * len(edges),  # None unknown, 1 on, 0 off
        "deg": [0] * n,  # edges on
        "unk": [len(incident[i]) for i in range(n)],  # edges unknown
        "end": list(range(n)),  # other end of the path a tile ends
        "on": 0,
    }

    def set_edge(s, e, value, todo):
        if s["edge"][e] is not None:
            if s["edge"][e] != value:
                raise Contradiction
            return
        a, b = edges[e]
        s["edge"][e] = value
        if value:
            end = s["end"]
            ea, eb = end[a], end[b]
            if ea == b:  # closes a loop: only fine as the very last edge
                if s["on"] + 1 != n:
                    raise Contradiction
            else:
                end[ea], end[eb] = eb, ea
            s["deg"][a] += 1
            s["deg"][b] += 1
            s["on"] += 1
            if s["deg"][a] > 2 or s["deg"][b] > 2:
                raise Contradiction
            if ea != b and s["on"] + 1 != n:
                closing = edge_of.get((ea, eb))
                if closing is not None and s["edge"][closing] is None:
                    todo.append(("off", closing))
        s["unk"][a] -= 1
        s["unk"][b] -= 1
        todo.append(("tile", a))
        todo.append(("tile", b))

    def propagate(s, todo):
        while todo:
            kind, x = todo.pop()
            if kind == "off":
                set_edge(s, x, 0, todo)
                continue
            deg, unk = s["deg"][x], s["unk"][x]
            if deg + unk < 2:
                raise Contradiction
            if unk and (deg == 2 or deg + unk == 2):
                fill = 0 if deg == 2 else 1
                for e in incident[x]:
                    if s["edge"][e] is None:
                        set_edge(s, e, fill, todo)

    todo = []
    for i, (r, c) in enumerate(cells):
        ch = grid[r][c]
        if ch in SHAPES:
            for d in range(4):
                j = index.get((r + DIRS[d][0], c + DIRS[d][1]))
                if j is not None:
                    set_edge(state, edge_of[(i, j)], int(SHAPES[ch][d]), todo)
    todo += [("tile", i) for i in range(n)]
    propagate(state, todo)

    def search(s):
        if s["on"] == n:
            return s
        tile = min(
            (i for i in range(n) if s["unk"][i] and s["deg"][i] < 2),
            key=lambda i: s["unk"][i],
        )
        e = next(e for e in incident[tile] if s["edge"][e] is None)
        for value in (1, 0):
            t = {k: v[:] if isinstance(v, list) else v for k, v in s.items()}
            try:
                todo = []
                set_edge(t, e, value, todo)
                propagate(t, todo)
            except Contradiction:
                continue
            found = search(t)
            if found:
                return found
        return None

    solved = search(state)
    assert solved, "no single loop exists"
    for i, (r, c) in enumerate(cells):
        sides = tuple(
            (j := index.get((r + dr, c + dc))) is not None
            and solved["edge"][edge_of[(i, j)]] == 1
            for dr, dc in DIRS
        )
        grid[r][c] = next(s for s, conn in SHAPES.items() if conn == sides)
    return grid


def part2(text: str) -> int:
    return print_time(repair(text))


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

    assert ["".join(row) for row in repair(EXAMPLE_1)] == [
        "F-7#F7",
        "L7|FJ|",
        "FJLJFJ",
        "L7F7L7",
        "FJ|L7|",
        "L-J#LJ",
    ]
    assert part2(EXAMPLE_1) == 662985
    assert ["".join(row) for row in repair(EXAMPLE_3)] == [
        "F7F-7F7F-7",
        "|||FJ||L7|",
        "||||FJL-J|",
        "|LJLJF---J",
        "L--7#L---7",
        "F--JF-7F7|",
        "|F7#L7||||",
        "|||F7|LJLJ",
        "|||||L---7",
        "LJLJL----J",
    ]
    assert part2(EXAMPLE_3) == 2663193
    print("Part 2:", part2(text))
