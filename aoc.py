"""Small helper for Advent of Code 2026.

Usage from a day's solution:
    from aoc import get_input
    data = get_input(1)

The input is downloaded once (using the AOC_SESSION environment variable)
and cached in inputs/dayXX.txt, which is git-ignored.
"""
import os
import pathlib
import urllib.request

YEAR = 2026
ROOT = pathlib.Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
USER_AGENT = "personal advent-of-code-2026 solutions (python urllib)"


def _windows_user_env(name: str):
    """Read a user environment variable straight from the Windows registry,
    so a value saved after this terminal was opened is still found."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            return winreg.QueryValueEx(key, name)[0]
    except (ImportError, OSError):
        return None


def get_input(day: int) -> str:
    INPUTS.mkdir(exist_ok=True)
    path = INPUTS / f"day{day:02d}.txt"
    if path.exists():
        return path.read_text()

    session = os.environ.get("AOC_SESSION") or _windows_user_env("AOC_SESSION")
    if not session:
        raise SystemExit(
            "AOC_SESSION is not set. Save your adventofcode.com session cookie "
            "as a user environment variable named AOC_SESSION."
        )

    req = urllib.request.Request(
        f"https://adventofcode.com/{YEAR}/day/{day}/input",
        headers={"Cookie": f"session={session}", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req) as resp:
        text = resp.read().decode()
    path.write_text(text)
    return text
