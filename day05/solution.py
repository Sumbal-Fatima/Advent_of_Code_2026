"""Advent of Code 2026 - Day 5: Rhythmic Factory"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from aoc import get_input


def press(value: int, button: str) -> int:
    """Return the displayed value after pressing one button."""
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        a, b = button.split("->")
        return int(str(value).replace(a, b))
    return int(button) if value == 0 else int(str(value) + button)


def reachable(buttons: list[str], presses: int) -> set[int]:
    """Every value reachable from 0 with at most `presses` button presses."""
    seen = frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons}
        seen = seen | frontier
    return seen


def parse(text: str) -> list[str]:
    return re.findall(r"\[([^\]]+)\]", text)


def part1(buttons: list[str]) -> int:
    """Sum of every distinct value reachable in at most three presses."""
    return sum(reachable(buttons, 3))


def part2(buttons: list[str]) -> int:
    """Sum of every value reachable with any number of presses, on a screen
    that shows at most four digits (a press that would exceed it does nothing)."""
    seen = {0}
    stack = [0]
    while stack:
        value = stack.pop()
        for button in buttons:
            new = press(value, button)
            if new <= 9999 and new not in seen:
                seen.add(new)
                stack.append(new)
    return sum(seen)


if __name__ == "__main__":
    assert press(0, "3") == 3 and press(3, "3") == 33
    assert press(0, "*11") == 0 and press(123, "*11") == 1353
    assert press(118, "/7") == 16 and press(16, "/7") == 2
    assert press(101, "1->8") == 808 and press(0, "0->8") == 8
    assert press(123, "oct") == 173 and press(173, "oct") == 255
    assert press(26, "bksp") == 2 and press(2, "bksp") == 0 and press(0, "bksp") == 0

    example = parse("[9] [*9] [/2] [1->9] [oct] [bksp]")
    assert sorted(reachable(example, 3)) == [
        0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143,
        729, 819, 891, 999,
    ]
    assert part1(example) == 4268
    assert part2(example) == 35332647

    buttons = parse(get_input(5))
    print("Part 1:", part1(buttons))
    print("Part 2:", part2(buttons))
