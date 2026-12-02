"""Advent of Code 2026 - Day 1: Dusty Shed"""
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input


def parse(text: str) -> list[int]:
    return [int(line) for line in text.split()]


def part1(ids: list[int]) -> int:
    """Multiply together the three IDs that appear most often."""
    result = 1
    for value, _count in Counter(ids).most_common(3):
        result *= value
    return result


EXAMPLE = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76"

if __name__ == "__main__":
    assert part1(parse(EXAMPLE)) == 186276

    ids = parse(get_input(1))
    print("Part 1:", part1(ids))
