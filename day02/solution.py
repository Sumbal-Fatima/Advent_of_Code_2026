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


if __name__ == "__main__":
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35

    program = get_input(2).strip()
    print("Part 1:", part1(program))
