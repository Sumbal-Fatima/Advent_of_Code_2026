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


def holds(op, limit, acc: int) -> bool:
    """Whether the instruction's condition lets it run for this accumulator."""
    return op is None or (acc < limit if op == "<" else acc > limit)


def preimage(program, target: int) -> list[int]:
    """Every starting accumulator that ends at `target`.

    Walk the program backwards. For a value v after an instruction there are
    at most two values it could have come from: v itself (if the condition
    was false at v, so nothing ran) and the value u the instruction turns
    into v (if the condition was true at u). Each instruction is a bijection
    when it runs, so u is unique.
    """
    values = {target}
    for kind, value, op, limit in reversed(program):
        prev = set()
        for v in values:
            if op is not None and not holds(op, limit, v):
                prev.add(v)
            u = v - value if kind == "+" else value - v
            if holds(op, limit, u):
                prev.add(u)
        values = prev
    return sorted(values)


def count_preimage(program, target: int) -> int:
    """How many starting accumulators end at `target`, without listing them.

    The program is piecewise x -> x + c or x -> c - x, so it is one-to-one on
    each piece. Run the whole number line forward as intervals: each interval
    stands for one piece of starting values, and its image is the interval
    itself. Pieces that land on the same interval are merged with a count, so
    the number of intervals stays small even when the pieces number in the
    trillions. The answer is the total count of intervals containing target.
    """
    inf = float("inf")
    state = {(-inf, inf): 1}
    for kind, value, op, limit in program:
        nxt: dict[tuple, int] = {}

        def add(lo, hi, n):
            if lo <= hi:
                nxt[(lo, hi)] = nxt.get((lo, hi), 0) + n

        for (lo, hi), n in state.items():
            if op == "<":
                ran, kept = (lo, min(hi, limit - 1)), (max(lo, limit), hi)
            elif op == ">":
                ran, kept = (max(lo, limit + 1), hi), (lo, min(hi, limit))
            else:
                ran, kept = (lo, hi), (1, 0)
            add(*kept, n)
            a, b = ran
            if a <= b:
                if kind == "+":
                    add(a + value, b + value, n)
                else:
                    add(value - b, value - a, n)
        state = nxt
    return sum(n for (lo, hi), n in state.items() if lo <= target <= hi)


def part2(text: str) -> int:
    """How many location IDs produce item number 2026."""
    return count_preimage(parse(text), 2026)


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
    assert preimage(parse(EXAMPLE), 2026) == [
        412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
    ]
    assert part2(EXAMPLE) == 40
    assert len(preimage(parse(EXAMPLE), 1234)) == count_preimage(parse(EXAMPLE), 1234)

    text = get_input(11)
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
