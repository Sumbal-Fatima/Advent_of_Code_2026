"""Advent of Code 2026 - Day 2: Fulminating Farmland"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input

COLORS = "roygbv"


def part1(program: str) -> int:
    """Total distance travelled, always moving to the next waypoint of the
    requested color on the repeating roygbv track (staying put is not allowed)."""
    pos = 0  # index into COLORS; the robot starts on red
    total = 0
    for ch in program:
        target = COLORS.index(ch)
        step = (target - pos) % 6 or 6
        total += step
        pos = target
    return total


def part2(program: str) -> int:
    """Rearrange the program greedily: at every step use the remaining color
    that moves the robot the furthest."""
    remaining = {c: program.count(c) for c in COLORS}
    pos = 0
    total = 0
    for _ in range(len(program)):
        # Distance 6 is the current color, 5 the color just behind it, etc.
        for dist in range(6, 0, -1):
            target = (pos + dist) % 6
            if remaining[COLORS[target]]:
                break
        remaining[COLORS[target]] -= 1
        total += dist
        pos = target
    return total


if __name__ == "__main__":
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35
    assert part2("rybryb") == 32
    assert part2("vrvbvg") == 33
    assert part2("groovyyoyo") == 55
    assert part2("roygbvroygbvroygbv") == 103

    program = get_input(2).strip()
    print("Part 1:", part1(program))
    print("Part 2:", part2(program))
