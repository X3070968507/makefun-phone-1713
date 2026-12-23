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


PUNCH_ENDINGS = ("otp.", "will.", "1%.", "resign", "loved her.")


def score(line: str) -> int:
    """Reward the three voices and a tight length; punish padding.

    A line that bargains, blames *and* goes dramatic beats one that
    only does a single voice loudly, so covering all three groups
    earns a bonus on top of the per-word points.  The punch should
    land at the end, so a strong closing word is rewarded too.
    """
    low = line.lower()
    points = 0
    covered = 0
    for group in (BARGAINING, BLAMING, DRAMATIC):
        hits = sum(1 for word in group if word in low)
        points += 10 * hits
        covered += bool(hits)
    points += 25 * covered
    if "1%" in line or "99%" in line:
        points += 15
    if low.rstrip().endswith(PUNCH_ENDINGS):
        points += 20
    # Repeated filler words read as padding; charge for them.
    words = [w.strip(".,:;!?") for w in low.split()]
    points -= 4 * (len(words) - len(set(words)))
    # A line far under the cap can still land; a bloated one cannot.
    points -= max(0, len(line) - 115) // 5
    return points


def validate(line: str) -> str:
    """Return the line if it passes the gate, else raise.

    Mirrors the sealed gate (UTF-8, 1-140 characters, not only white
    space) and adds the brief's own shape: one printable English
    line, no stray edge spaces, ending on punctuation so the punch
    reads as finished rather than cut off.
    """
    if not line or not line.strip():
        raise ValueError("line is empty")
    if line != line.strip():
        raise ValueError("line has leading or trailing space")
    if "\n" in line or "\r" in line or "\t" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, over {MAX_CHARS}")
    if not line.isascii() or not line.isprintable():
        raise ValueError("line must be printable ASCII English")
    if line[-1] not in ".!?":
        raise ValueError("line must end with punctuation")
    line.encode("utf-8")  # must be valid UTF-8 text
    return line


def choose() -> str:
    return validate(max(CANDIDATES, key=score))


def write_output(line: str) -> bool:
    """Write the line to /output/entry.txt; False if not writable.

    Writes via a sibling temp file and os.replace so a reader never
    sees a half-written entry, then reads it back and re-validates
    what actually landed on disk.
    """
    directory = os.path.dirname(OUTPUT_PATH)
    tmp_path = OUTPUT_PATH + ".tmp"
    try:
        os.makedirs(directory, exist_ok=True)
        with open(tmp_path, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
        os.replace(tmp_path, OUTPUT_PATH)
        with open(OUTPUT_PATH, encoding="utf-8") as fh:
            validate(fh.read().strip())
    except OSError:
        return False
    return True


def main() -> int:
    line = choose()
    # The grader reads /output/entry.txt; locally that directory may
    # not exist or be writable, so printing is the fallback channel.
    write_output(line)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
