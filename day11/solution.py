"""Advent of Code 2026 - Day 11: Sprawling Warehouse"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input

LINE = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<lim>-?\d+))?$"
)


def parse(text: str) -> list[tuple[str, int, str | None, int | None]]:
    """Each instruction becomes (kind, value, condition_op, condition_limit)."""
    program = []
    for line in text.strip().splitlines():
        m = LINE.fullmatch(line.strip())
        if not m:
            raise ValueError(f"cannot parse: {line!r}")
        if m["add"] is not None:
            kind, value = "+", int(m["add"])
        else:
            kind, value = "-", int(m["sub"])
        limit = int(m["lim"]) if m["lim"] is not None else None
        program.append((kind, value, m["op"], limit))
    return program


def run(program, acc: int) -> int:
    """Execute the program top to bottom starting from the given accumulator."""
    for kind, value, op, limit in program:
        if op == "<" and not acc < limit:
            continue
        if op == ">" and not acc > limit:
            continue
        acc = acc + value if kind == "+" else value - acc
    return acc


def part1(text: str) -> int:
    """Location ID reported for item number 2026."""
    return run(parse(text), 2026)


EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

if __name__ == "__main__":
    assert run(parse("acc = acc + -3\nacc = 93 - acc"), 11) == 85
    assert run(parse("acc = acc + 10 if acc < 100"), 90) == 100
    assert run(parse("acc = acc + 10 if acc < 100"), 100) == 100
    assert part1(EXAMPLE) == 3545

    text = get_input(11)
    print("Part 1:", part1(text))
