"""Advent of Code 2026 - Day 3: Foggy Forest"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input


def part1(grid: str) -> int:
    """Count grid-aligned squares (side >= 1) with a tree at all four corners."""
    rows = grid.split()
    trees = [[x for x, ch in enumerate(row) if ch == "#"] for row in rows]
    tree_set = {(y, x) for y, xs in enumerate(trees) for x in xs}
    total = 0
    for y, xs in enumerate(trees):
        for i, left in enumerate(xs):
            for right in xs[i + 1:]:
                bottom = y + right - left
                if (bottom, left) in tree_set and (bottom, right) in tree_set:
                    total += 1
    return total


def part2(grid: str) -> int:
    """Count squares at any rotation with a tree at all four corners.

    Going around a square, exactly one of its four sides points along (dx, dy)
    with dx > 0 and dy >= 0, so each square is counted once from that side.
    """
    trees = [(x, y) for y, row in enumerate(grid.split())
             for x, ch in enumerate(row) if ch == "#"]
    tree_set = set(trees)
    total = 0
    for x1, y1 in trees:
        for x2, y2 in trees:
            dx, dy = x2 - x1, y2 - y1
            if dx > 0 and dy >= 0:
                if (x1 - dy, y1 + dx) in tree_set and (x2 - dy, y2 + dx) in tree_set:
                    total += 1
    return total


if __name__ == "__main__":
    assert part1("#...#\n.....\n.....\n.....\n#...#") == 1
    assert part1(".#..#\n.....\n.....\n.#..#\n.....") == 1
    assert part1(".....\n.....\n.##..\n.##..\n.....") == 1
    assert part1("#.###\n.##.#\n##.##\n.#.#.\n.##.#") == 1
    assert part1("#..#\n.##.\n.##.\n#..#") == 2
    assert part1("#...#\n.....\n..#.#\n.....\n#.#.#") == 2
    assert part1("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#") == 2
    assert part1(".##..\n.##.#\n.....\n#.##.\n..##.") == 2
    assert part1("#.#.#\n.....\n#.#.#\n.....\n#.#.#") == 5
    assert part1("\n".join(["#####"] * 5)) == 30

    assert part2("#...#\n.....\n.....\n.....\n#...#") == 1
    assert part2(".#...\n....#\n.....\n#....\n...#.") == 1
    assert part2("..#..\n.....\n#...#\n.....\n..#..") == 1
    assert part2("....#..\n.......\n#......\n.......\n......#\n.......\n..#....") == 1
    assert part2("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#") == 6
    assert part2("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..") == 6
    assert part2("#.###\n.##.#\n##.##\n.#.#.\n.##.#") == 5
    assert part2("\n".join(["#######"] * 7)) == 196

    grid = get_input(3)
    print("Part 1:", part1(grid))
    print("Part 2:", part2(grid))
