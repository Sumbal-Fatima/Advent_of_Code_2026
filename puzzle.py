"""Print a day's puzzle description (all unlocked parts) and the answers
already accepted by Advent of Code. Nothing is saved to disk.

    python puzzle.py 3
"""
import html
import re
import sys
import urllib.request

from aoc import USER_AGENT, YEAR, _windows_user_env
import os


def main(day: int) -> None:
    session = os.environ.get("AOC_SESSION") or _windows_user_env("AOC_SESSION")
    if not session:
        raise SystemExit("AOC_SESSION is not set.")
    req = urllib.request.Request(
        f"https://adventofcode.com/{YEAR}/day/{day}",
        headers={"Cookie": f"session={session}", "User-Agent": USER_AGENT},
    )
    page = urllib.request.urlopen(req).read().decode()
    for part in re.findall(r'<article class="day-desc">(.*?)</article>', page, re.S):
        part = re.sub(r"<pre><code>(.*?)</code></pre>",
                      lambda m: "\n```\n" + m.group(1) + "\n```\n", part, flags=re.S)
        part = re.sub(r"<li>", "- ", part)
        part = re.sub(r"<[^>]+>", "", part)
        print(html.unescape(part))
        print("=" * 60)
    print("Accepted answers:", re.findall(r"Your puzzle answer was <code>(.*?)</code>", page))
    print("Logged in:", "[Log Out]" in page)


if __name__ == "__main__":
    main(int(sys.argv[1]))
