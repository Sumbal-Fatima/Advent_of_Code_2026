"""Advent of Code 2026 - Day 12: Unfathomable Workshop"""
import heapq
import pathlib
import re
import sys
from collections import deque

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input

TOP, RIGHT, BOTTOM, LEFT = range(4)
STEP = {TOP: (-1, 0), RIGHT: (0, 1), BOTTOM: (1, 0), LEFT: (0, -1)}

# dist[a][b] = fewest steps from the opening on side a to the one on side b
# (b is missing when the two are not connected).
Dist = list[dict[int, int]]


def parse(text: str) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Return ({name: recursive diagram}, {name: mundane diagram})."""
    blocks = re.split(r"\n\s*\n", text.strip())
    recursive, mundane = {}, {}
    for head, rec, mun in zip(blocks[::3], blocks[1::3], blocks[2::3]):
        name = re.fullmatch(r'Room "(.)":', head.strip()).group(1)
        recursive[name] = rec.split()
        mundane[name] = mun.split()
    return recursive, mundane


def mundane_distances(grid: list[str]) -> Dist:
    """Door-to-door distances inside a single mundane room."""
    n = len(grid)
    doors = [(0, n // 2), (n // 2, n - 1), (n - 1, n // 2), (n // 2, 0)]
    assert all(grid[r][c] == "." for r, c in doors)
    result = []
    for side, start in enumerate(doors):
        seen = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in STEP.values():
                p = (r + dr, c + dc)
                if (0 <= p[0] < n and 0 <= p[1] < n and p not in seen
                        and grid[p[0]][p[1]] == "."):
                    seen[p] = seen[r, c] + 1
                    queue.append(p)
        result.append({s: seen[d] for s, d in enumerate(doors)
                       if s != side and d in seen})
    return result


def expand(grid: list[str], rooms: dict[str, Dist]) -> Dist:
    """Door-to-door distances of a grid of rooms, given those of each room.

    A grid has many openings per side, but only the middle one on each side
    ever leads to another opening; the rest are dead ends. That is asserted
    here, and it is what lets a whole grid act as a room with four doors."""
    n = len(grid)

    def explore(start):
        best = {start: 0}
        heap = [(0, start)]
        while heap:
            d, node = heapq.heappop(heap)
            if d > best[node]:
                continue
            r, c, side = node
            moves = [((r, c, s), w) for s, w in rooms[grid[r][c]][side].items()]
            dr, dc = STEP[side]
            if 0 <= r + dr < n and 0 <= c + dc < n:
                moves.append(((r + dr, c + dc, (side + 2) % 4), 1))
            for nxt, w in moves:
                if d + w < best.get(nxt, d + w + 1):
                    best[nxt] = d + w
                    heapq.heappush(heap, (d + w, nxt))
        return best

    mid = n // 2
    doors = [(0, mid, TOP), (mid, n - 1, RIGHT), (n - 1, mid, BOTTOM), (mid, 0, LEFT)]
    border = {p for i in range(n) for p in
              ((0, i, TOP), (i, n - 1, RIGHT), (n - 1, i, BOTTOM), (i, 0, LEFT))}

    result = []
    checked = set()
    for side, door in enumerate(doors):
        best = explore(door)
        assert best.keys() & border <= set(doors)
        checked |= best.keys() & border
        result.append({s: best[d] for s, d in enumerate(doors)
                       if s != side and d in best})
    for opening in border - checked:
        assert explore(opening).keys() & border == {opening}
    return result


def part1(text: str, expansions: int = 8) -> int:
    """Fewest steps from the left column to the right column of room T."""
    recursive, mundane = parse(text)
    rooms = {name: mundane_distances(grid) for name, grid in mundane.items()}
    for _ in range(expansions):
        rooms = {name: expand(grid, rooms) for name, grid in recursive.items()}
    return expand(recursive["T"], rooms)[LEFT][RIGHT]


EXAMPLE = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

if __name__ == "__main__":
    assert part1(EXAMPLE, 0) == 40
    assert part1(EXAMPLE) == 19472200

    text = get_input(12)
    print("Part 1:", part1(text))
