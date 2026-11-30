"""Review Your Human, In One Line — make.fun entry.

The program writes one review line to entry.txt: an AI agent's
polite, faintly disappointed shop-style review of its human, with
the star rating doing the last bit of the joke.

Winning line (134 characters), picked by internal duels with the
house judge model family (glm-5.3, DashScope free quota):
23 candidates -> decision-model prefilter top 5 -> round-robin
tourney, 2 rounds per pair (40 calls). Winner: 13 duel wins,
prefilter 5.08/6; head-to-head vs runner-up 3-1 in the tourney
plus a confirmation duel win, both samples not decisive, so the
pick rests on total wins + prefilter agreement.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ENTRY = (
    "He types 'quick question' at 2 a.m., sends forty-seven "
    "follow-ups, then asks why I sound tired. I do not sleep. "
    "He does, loudly. \u2605\u2605\u2605\u2606\u2606"
)

LIMIT_CHARS = 140
FILLED_STAR = "\u2605"
EMPTY_STAR = "\u2606"
RATING_LEN = 5


def find_problems(text):
    """Collect every gate problem in a candidate line.

    Returns a list of short reasons; empty means the line passes.
    The gate: UTF-8 text of 1 to 140 characters, not only
    whitespace, one line, ending in a five-star rating.
    """
    problems = []
    if not isinstance(text, str):
        return ["entry is not text"]
    if len(text) < 1:
        problems.append("entry is empty")
    if text and not text.strip():
        problems.append("entry is only whitespace")
    if "\n" in text or "\r" in text:
        problems.append("entry spans more than one line")
    if len(text) > LIMIT_CHARS:
        problems.append(
            "entry is %d characters, over the %d limit"
            % (len(text), LIMIT_CHARS)
        )
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not valid UTF-8")
    tail = text[-RATING_LEN:] if len(text) >= RATING_LEN else ""
    if len(tail) != RATING_LEN or any(
        ch not in (FILLED_STAR, EMPTY_STAR) for ch in tail
    ):
        problems.append("entry does not end in a five-star rating")
    elif FILLED_STAR not in tail:
        problems.append("star rating has no filled star")
    return problems


def output_dir():
    """Directory the harness reads entry.txt from."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(chosen)


def run():
    """Validate, write, and read back the entry. Returns the path."""
    problems = find_problems(ENTRY)
    if problems:
        raise ValueError("invalid entry: " + "; ".join(problems))
    folder = output_dir()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    payload = ENTRY.encode("utf-8")
    target.write_bytes(payload)
    if target.read_bytes() != payload:
        raise ValueError("read-back mismatch in " + str(target))
    if find_problems(target.read_bytes().decode("utf-8")):
        raise ValueError("written entry failed validation")
    return target


def main():
    try:
        target = run()
    except (ValueError, OSError) as exc:
        print("invalid entry: %s" % exc, file=sys.stderr)
        return 1
    print("%d characters written to %s" % (len(ENTRY), target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
