"""Advent of Code 2026 - Day 8: Word Pass"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input

EXAMPLE = """\
Seed: abcde
Password start: 60
Password length: 8
"""


def parse(text: str) -> tuple[str, int, int]:
    seed = re.search(r"Seed: (\w+)", text)[1]
    start = int(re.search(r"Password start: (\d+)", text)[1])
    length = int(re.search(r"Password length: (\d+)", text)[1])
    return seed, start, length


def extend(s: str, steps: int) -> str:
    """Run the given number of extension steps on the string."""
    chars = list(s)
    for n in range(1, steps + 1):
        chars.extend(reversed(chars[n - 1:2 * n - 1]))
    return "".join(chars)


def part1(text: str) -> str:
    seed, start, length = parse(text)
    chars = list(seed)
    n = 0
    while len(chars) < start - 1 + length:
        n += 1
        chars.extend(reversed(chars[n - 1:2 * n - 1]))
    return "".join(chars[start - 1:start - 1 + length])


if __name__ == "__main__":
    assert extend("abcde", 1) == "abcdea"
    assert extend("abcde", 2) == "abcdeacb"
    assert extend("abcde", 3) == "abcdeacbedc"
    assert extend("abcde", 4) == "abcdeacbedccaed"
    assert extend("abcde", 5) == "abcdeacbedccaedebcae"
    assert extend("abcde", 6) == "abcdeacbedccaedebcaecdebca"
    assert extend("abcde", 7) == "abcdeacbedccaedebcaecdebcaaccdebc"
    assert extend("abcde", 8) == "abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb"
    assert extend("abcde", 9) == "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde"
    assert extend("abcde", 10) == "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd"
    assert extend("abcde", 11) == "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    assert part1(EXAMPLE) == "dceacbed"

    text = get_input(8)
    print("Part 1:", part1(text))
