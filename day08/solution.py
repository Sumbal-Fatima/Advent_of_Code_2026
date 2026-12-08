"""Advent of Code 2026 - Day 8: Word Pass"""
import pathlib
import re
import sys
from math import isqrt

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


def char_at(seed: str, i: int) -> str:
    """Letter at 0-based index i of the (conceptually infinite) extended string,
    without building it.

    After step n the length is L(n) = len(seed) + n(n+1)/2. Step n appended
    the letters at indexes n-1 .. 2n-2 in reverse, so the j-th letter of that
    block (j = 0..n-1) is a copy of index 2n-2-j. That index is always much
    smaller than i, so we follow the copies back until we land in the seed."""
    base = len(seed)
    while i >= base:
        k = i - base  # we need the step n with (n-1)n/2 <= k < n(n+1)/2
        n = (isqrt(8 * k + 1) + 1) // 2
        while (n - 1) * n // 2 > k:
            n -= 1
        while n * (n + 1) // 2 <= k:
            n += 1
        j = k - (n - 1) * n // 2
        i = 2 * n - 2 - j
    return seed[i]


def part2(text: str, shift: int = 100_000_000_000_000) -> str:
    seed, start, length = parse(text)
    first = start - 1 + shift
    return "".join(char_at(seed, first + k) for k in range(length))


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
    # char_at must match the real string letter by letter.
    long = extend("abcde", 200)
    assert all(char_at("abcde", i) == ch for i, ch in enumerate(long))
    assert part2(EXAMPLE, shift=0) == "dceacbed"
    assert part2(EXAMPLE) == "edebcaac"

    text = get_input(8)
    print("Part 1:", part1(text))
    assert part2(text, shift=0) == part1(text)
    print("Part 2:", part2(text))
