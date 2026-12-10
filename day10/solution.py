"""Advent of Code 2026 - Day 10: Icy Expanse"""
import heapq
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


def broadcast_instructions(region: str) -> int:
    """Fewest broadcast moves (every robot gets the same move; a robot that
    would hit a wall stays put) until every robot sits on a shelter.

    In these maps each robot is walled into its own area with exactly one
    shelter, so the goal is "every robot on the shelter of its own area".
    A* over the combined positions; the heuristic is the largest distance any
    single robot still has to its shelter. One move changes each robot's
    distance by at most one, so the heuristic never overestimates and the
    first time the goal comes off the heap its move count is the minimum."""
    grid = region.splitlines()
    shelters = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"}
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]

    moves, to_shelter, start, goal = [], [], [], []
    for robot in robots:
        area = list(distances(grid, robot))
        index = {p: i for i, p in enumerate(area)}
        own = [p for p in area if p in shelters]
        assert len(own) == 1, "each robot's area must hold exactly one shelter"
        # moves[k][cell][d] = where robot k ends up after a broadcast move d
        moves.append([[index.get((r + dr, c + dc), i) for dr, dc in DIRS]
                      for i, (r, c) in enumerate(area)])
        dist = distances(grid, own[0])
        to_shelter.append([dist[p] for p in area])
        start.append(index[robot])
        goal.append(index[own[0]])

    count = len(robots)
    start, goal = tuple(start), tuple(goal)

    def h(state):
        return max(to_shelter[k][state[k]] for k in range(count))

    best = {start: 0}
    heap = [(h(start), 0, start)]
    while heap:
        _, steps, state = heapq.heappop(heap)
        if state == goal:
            return steps
        if steps > best[state]:
            continue
        for d in range(len(DIRS)):
            nxt = tuple(moves[k][state[k]][d] for k in range(count))
            if steps + 1 < best.get(nxt, float("inf")):
                best[nxt] = steps + 1
                heapq.heappush(heap, (steps + 1 + h(nxt), steps + 1, nxt))
    raise ValueError("robots can never all be in shelters together")


def part2(text: str) -> int:
    product = 1
    for region in text.strip().split("\n\n"):
        product *= broadcast_instructions(region)
    return product


if __name__ == "__main__":
    regions = EXAMPLE.strip().split("\n\n")
    assert min_instructions(regions[0]) == 28
    assert min_instructions(regions[1]) == 36
    assert min_instructions(regions[2]) == 48
    assert part1(EXAMPLE) == 48384

    text = get_input(10)
    print("Part 1:", part1(text))

    assert [broadcast_instructions(r) for r in regions] == [21, 16, 34]
    print("Part 2:", part2(text))
