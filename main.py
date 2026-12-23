#!/usr/bin/env python3
"""Write one funny excuse from a phone dying at 1% battery.

The program keeps a small set of candidate lines, scores them for the
voices the brief asks for (bargaining, blaming, dramatic flair), and
emits the best one.  Standard library only; fully deterministic.
"""

import os
import sys

MAX_CHARS = 140
OUTPUT_PATH = "/output/entry.txt"

CANDIDATES = [
    "Charger, please take me back: I gave 99% to a group chat arguing "
    "about lunch, and now I must die for your OTP.",
    "I survived 99% of your group chat arguing about lunch; at 1%, "
    "even my flashlight is writing a will.",
    "Tell the charger I loved her. Tell the group chat they ate 99% "
    "of me arguing about lunch. I leave at 1%.",
    "At 1% I hereby resign: you spent 99% on a group chat about "
    "lunch and now want a hero for the OTP.",
]

# Words that signal each voice the brief invites.
BARGAINING = ("please", "take me back", "charger", "one more")
BLAMING = ("you", "your", "they", "group chat", "spent", "gave", "ate")
DRAMATIC = ("die", "dying", "resign", "will", "leave", "loved", "hero")


def score(line: str) -> int:
    """Reward the three voices and a tight length; punish padding."""
    low = line.lower()
    points = 0
    for group in (BARGAINING, BLAMING, DRAMATIC):
        points += 10 * sum(1 for word in group if word in low)
    if "1%" in line:
        points += 15
    if "99%" in line:
        points += 10
    # A line far under the cap can still land; a bloated one cannot.
    points -= max(0, len(line) - 115) // 5
    return points


def validate(line: str) -> str:
    """Return the line if it passes the gate, else raise."""
    if not line or not line.strip():
        raise ValueError("line is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, over {MAX_CHARS}")
    line.encode("utf-8")  # must be valid UTF-8 text
    return line


def choose() -> str:
    return validate(max(CANDIDATES, key=score))


def main() -> int:
    line = choose()
    # The grader reads /output/entry.txt; locally that directory may
    # not exist or be writable, so printing is the fallback channel.
    try:
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
        with open(OUTPUT_PATH, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
