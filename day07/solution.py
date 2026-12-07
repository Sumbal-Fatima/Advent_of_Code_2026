"""Advent of Code 2026 - Day 7: Lava Flows"""
import pathlib
import re
import sys
from fractions import Fraction

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input


def parse(text: str) -> dict[str, tuple]:
    """Map each location name to its rule."""
    rules = {}
    for line in text.strip().splitlines():
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            rules[m[1]] = ("at", int(m[2]), int(m[3]))
        elif m := re.fullmatch(r"([A-Z]+) is ([-+]?\d+),([-+]?\d+) from ([A-Z]+)", line):
            rules[m[1]] = ("from", int(m[2]), int(m[3]), m[4])
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            rules[m[1]] = ("between", m[2], m[3])
        else:
            raise ValueError(line)
    return rules


def locate(rules: dict[str, tuple], name: str) -> tuple[Fraction, Fraction]:
    """Resolve a location, following only the rules it depends on (iteratively)."""
    known = {}
    stack = [name]
    while stack:
        cur = stack[-1]
        if cur in known:
            stack.pop()
            continue
        rule = rules[cur]
        if rule[0] == "at":
            known[cur] = (Fraction(rule[1]), Fraction(rule[2]))
        elif rule[0] == "from":
            base = rule[3]
            if base not in known:
                stack.append(base)
                continue
            known[cur] = (known[base][0] + rule[1], known[base][1] + rule[2])
        else:
            missing = [n for n in rule[1:] if n not in known]
            if missing:
                stack.extend(missing)
                continue
            a, b = known[rule[1]], known[rule[2]]
            known[cur] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        stack.pop()
    return known[name]


def part1(rules: dict[str, tuple]) -> str:
    x, y = locate(rules, "SHOVEL")
    assert x.denominator == 1 and y.denominator == 1, (x, y)
    return f"{x},{y}"


if __name__ == "__main__":
    example = parse("""\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""")
    assert locate(example, "B") == (10623, 13546)
    assert locate(example, "D") == (10501, 13717)
    assert locate(example, "C") == (10410, 13777)
    assert part1(example) == "10185,13797"

    rules = parse(get_input(7))
    print("Part 1:", part1(rules))
