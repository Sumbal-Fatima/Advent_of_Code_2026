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
