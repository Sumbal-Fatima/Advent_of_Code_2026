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


EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def solve_axis(text: str, axis: int) -> dict[str, Fraction]:
    """Treat every line as a linear equation on one axis and solve them all
    together (exact Gauss-Jordan elimination). Returns each location whose
    coordinate is fully determined. Unlike `locate`, this also works
    backwards, e.g. from "Z is between X and Y" with Z and Y known.
    Each equation is ({name: coefficient}, constant)."""
    equations = []
    for line in text.strip().splitlines():
        name, rule = line.split(" is ", 1)
        if rule.startswith("at "):
            value = int(rule[3:].split(",")[axis])
            equations.append(({name: Fraction(1)}, Fraction(value)))
        elif " from " in rule:
            offset, base = rule.split(" from ")
            delta = int(offset.split(",")[axis])
            equations.append(({name: Fraction(1), base: Fraction(-1)}, Fraction(delta)))
        else:
            a, b = rule[len("between "):].split(" and ")
            eq = {name: Fraction(2)}
            for end in (a, b):
                eq[end] = eq.get(end, Fraction(0)) - 1
            equations.append(({k: v for k, v in eq.items() if v}, Fraction(0)))

    pivots: dict[str, tuple[dict[str, Fraction], Fraction]] = {}
    for eq, const in equations:
        eq = dict(eq)
        # Substitute every variable that is already a pivot.
        for var in [v for v in eq if v in pivots]:
            factor = eq.pop(var, None)
            if factor is None:
                continue
            prow, pconst = pivots[var]
            for k, v in prow.items():
                if k != var:
                    eq[k] = eq.get(k, Fraction(0)) - factor * v
                    if eq[k] == 0:
                        del eq[k]
            const -= factor * pconst
        if not eq:
            assert const == 0, "instructions contradict each other"
            continue
        var = min(eq)
        factor = eq[var]
        eq = {k: v / factor for k, v in eq.items()}
        const /= factor
        # Remove the new pivot variable from all older pivot rows.
        for other, (orow, oconst) in pivots.items():
            if var in orow:
                g = orow.pop(var)
                for k, v in eq.items():
                    if k != var:
                        orow[k] = orow.get(k, Fraction(0)) - g * v
                        if orow[k] == 0:
                            del orow[k]
                pivots[other] = (orow, oconst - g * const)
        pivots[var] = (eq, const)
    return {v: c for v, (row, c) in pivots.items() if len(row) == 1}


def part2(text: str) -> str:
    """The barrel is buried under the location named X."""
    x, y = solve_axis(text, 0)["X"], solve_axis(text, 1)["X"]
    assert x.denominator == 1 and y.denominator == 1, (x, y)
    return f"{x},{y}"


if __name__ == "__main__":
    example = parse(EXAMPLE)
    assert locate(example, "B") == (10623, 13546)
    assert locate(example, "D") == (10501, 13717)
    assert locate(example, "C") == (10410, 13777)
    assert part1(example) == "10185,13797"
    # The linear solver must agree with the step-by-step one on the example.
    sx, sy = solve_axis(EXAMPLE, 0), solve_axis(EXAMPLE, 1)
    assert (sx["SHOVEL"], sy["SHOVEL"]) == (10185, 13797)
    # Backwards case: Z and Y known, X found from "Z is between X and Y".
    back = "Z is between X and Y\nZ is at 10,20\nY is at 14,30"
    assert part2(back) == "6,10"

    text = get_input(7)
    rules = parse(text)
    print("Part 1:", part1(rules))
    sx, sy = solve_axis(text, 0), solve_axis(text, 1)
    assert f"{sx['SHOVEL']},{sy['SHOVEL']}" == part1(rules)
    print("Part 2:", part2(text))
