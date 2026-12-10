"""Advent of Code 2026 - Day 10: Icy Expanse"""
import pathlib
import sys
from collections import deque
from functools import lru_cache

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input

EXAMPLE = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def distances(grid: list[str], start: tuple[int, int]) -> dict:
    """BFS distance from start to every reachable path/shelter tile."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if grid[nr][nc] != "#" and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                queue.append((nr, nc))
    return dist


def min_instructions(region: str) -> int:
    """Robots are interchangeable, so a robot that would have to pass another
    one can simply swap jobs with it at no extra cost. The answer is the
    cheapest assignment of robots to distinct shelters, with BFS distances
    through the maze, found by DP over the set of shelters already used."""
    grid = region.splitlines()
    robots, shelters = [], []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))
    inf = float("inf")
    cost = []
    for robot in robots:
        dist = distances(grid, robot)
        cost.append([dist.get(s, inf) for s in shelters])

    @lru_cache(maxsize=None)
    def best(i: int, used: int) -> float:
        if i == len(robots):
            return 0
        return min(
            (cost[i][j] + best(i + 1, used | 1 << j)
             for j in range(len(shelters)) if not used >> j & 1),
            default=inf,
        )

    result = best(0, 0)
    assert result < inf, "some robot cannot reach a free shelter"
    return result


def part1(text: str) -> int:
    product = 1
    for region in text.strip().split("\n\n"):
        product *= min_instructions(region)
    return product


if __name__ == "__main__":
    regions = EXAMPLE.strip().split("\n\n")
    assert min_instructions(regions[0]) == 28
    assert min_instructions(regions[1]) == 36
    assert min_instructions(regions[2]) == 48
    assert part1(EXAMPLE) == 48384

    text = get_input(10)
    print("Part 1:", part1(text))
