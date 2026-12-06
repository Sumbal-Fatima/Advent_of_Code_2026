"""Advent of Code 2026 - Day 6: Obscured Airfield"""
import pathlib
import sys
from collections import defaultdict, deque

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input


def parse(text: str) -> dict[int, set[int]]:
    """Undirected adjacency map of the lights."""
    graph = defaultdict(set)
    for line in text.strip().splitlines():
        light, others = line.split("-")
        for other in others.split(","):
            a, b = int(light), int(other)
            graph[a].add(b)
            graph[b].add(a)
    return graph


def distances(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


def part1(graph: dict[int, set[int]]) -> int:
    """The middle light is the one closest to all four corners (degree-2 lights)."""
    corners = [n for n, adj in graph.items() if len(adj) == 2]
    assert len(corners) == 4, corners
    side = round(len(graph) ** 0.5)
    assert side * side == len(graph) and side % 2 == 1
    corner_dists = [distances(graph, c) for c in corners]
    middle = [n for n in graph if all(d[n] == side - 1 for d in corner_dists)]
    assert len(middle) == 1, middle
    return middle[0]


def grid_positions(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    """Unfold the graph into (row, col) grid positions, using two corners on one side."""
    corners = [n for n, adj in graph.items() if len(adj) == 2]
    side = round(len(graph) ** 0.5)
    dist_a = distances(graph, corners[0])
    corner_b = next(c for c in corners[1:] if dist_a[c] == side - 1)
    dist_b = distances(graph, corner_b)
    positions = {}
    for n in graph:
        col = (dist_a[n] - dist_b[n] + side - 1) // 2
        positions[n] = (dist_a[n] - col, col)
    return positions


# All 8 rotations / reflections of the plane as 2x2 integer matrices.
ORIENTATIONS = [
    ((a, b), (c, d))
    for a, b, c, d in [
        (1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0),
        (-1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, -1, -1, 0),
    ]
]


def part2(graph: dict[int, set[int]], anchors: dict[int, tuple[int, int]], target: int) -> str:
    """Find the rotation/flip (and spacing) that puts the anchor lights in place."""
    pos = grid_positions(graph)
    ids = list(anchors)
    solutions = set()
    for (a, b), (c, d) in ORIENTATIONS:
        def apply(p, s, t):
            return (s * (a * p[0] + b * p[1]) + t[0], s * (c * p[0] + d * p[1]) + t[1])

        # Spacing from the first two anchors.
        g0, g1 = pos[ids[0]], pos[ids[1]]
        dx, dy = g1[0] - g0[0], g1[1] - g0[1]
        rx, ry = a * dx + b * dy, c * dx + d * dy
        tx, ty = anchors[ids[1]][0] - anchors[ids[0]][0], anchors[ids[1]][1] - anchors[ids[0]][1]
        scale = (tx * rx + ty * ry) // (rx * rx + ry * ry)
        if scale <= 0:
            continue
        base = apply(g0, scale, (0, 0))
        shift = (anchors[ids[0]][0] - base[0], anchors[ids[0]][1] - base[1])
        if all(apply(pos[i], scale, shift) == anchors[i] for i in ids):
            solutions.add(apply(pos[target], scale, shift))
    assert len(solutions) == 1, solutions
    x, y = solutions.pop()
    return f"{x},{y}"


if __name__ == "__main__":
    example = parse("""\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
""")
    assert part1(example) == 6

    graph = parse(get_input(6))
    print("Part 1:", part1(graph))

    assert part2(example, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7) == "12,22"
    print("Part 2:", part2(graph, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026))
