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


def part2(barcodes: list[str]) -> int:
    """The whole list is really one long barcode split by stray newlines."""
    return shortest("".join(barcodes))


if __name__ == "__main__":
    example = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    assert [shortest(b) for b in example] == [3, 2, 5, 4, 1, 1]
    assert part1(example) == 16

    example2 = """rro?? ?g ?g??? ??r????? ??g? ?? yy?v?o ???v b?g??
                  ?y??v?or ????r?o ?? ????? ?r??v?r""".split()
    assert part2(example2) == 16

    barcodes = get_input(4).split()
    print("Part 1:", part1(barcodes))
    print("Part 2:", part2(barcodes))
