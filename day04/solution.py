"""Advent of Code 2026 - Day 4: Perilous Pier"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input


def shortest(barcode: str) -> int:
    """Smallest period p such that all known colors at positions with the
    same index modulo p agree ('?' matches anything)."""
    for p in range(1, len(barcode) + 1):
        if all(len(set(barcode[i::p]) - {"?"}) <= 1 for i in range(p)):
            return p
    return 0


def part1(barcodes: list[str]) -> int:
    """Total number of instructions needed to reprint every barcode."""
    return sum(shortest(b) for b in barcodes)


if __name__ == "__main__":
    example = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    assert [shortest(b) for b in example] == [3, 2, 5, 4, 1, 1]
    assert part1(example) == 16

    barcodes = get_input(4).split()
    print("Part 1:", part1(barcodes))
