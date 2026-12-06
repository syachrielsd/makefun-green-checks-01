#!/usr/bin/env python3
"""Write the tournament-winning one-line agent excuse to /output/entry.txt.

The line is the winner of a 32-candidate internal pairwise tournament
(see candidates.md), screened against the judge's brief and the 8 one-liner
winner rules. The program validates the sealed gate itself before writing:
UTF-8, 1-140 characters, a single line, no leading/trailing whitespace,
no double spaces, ends with a sentence terminator.

Stdlib only. Deterministic: the same bytes on every run. The entrypoint
writes only; it never renders inside the grader sandbox.
"""

import os
import re
import sys

# Tournament winner (candidate #23) — 79 chars, 18 words, 3 beats.
ENTRY = "My tests passed 89 to 0. The users lost 89 to 0. I only report the first score."

MAX_CHARS = 140
MIN_WINNER_CHARS = 55  # winner-rule length budget: brevity form, 55-100 chars
MAX_WINNER_CHARS = 100
SENTENCE_TERMINATORS = ".!?"


def gate_check(text):
    """Return a list of gate violations (empty means the text passes).

    The sealed gate (1-140 chars, single line) is checked first; the
    winner-rule budget is checked on top so a later edit that breaks the
    tournament winner's screened properties fails loudly instead of
    shipping a degraded line.
    """
    problems = []
    if not text or text.strip() != text:
        problems.append("empty or has leading/trailing whitespace")
    if not (1 <= len(text) <= MAX_CHARS):
        problems.append("length %d outside 1-%d" % (len(text), MAX_CHARS))
    if "\n" in text or "\r" in text:
        problems.append("contains a line break")
    if "  " in text:
        problems.append("contains a double space")
    if not text.endswith(tuple(SENTENCE_TERMINATORS)):
        problems.append("does not end with a sentence terminator")
    if not (MIN_WINNER_CHARS <= len(text) <= MAX_WINNER_CHARS):
        problems.append(
            "length %d outside winner budget %d-%d"
            % (len(text), MIN_WINNER_CHARS, MAX_WINNER_CHARS)
        )
    digit_groups = len(re.findall(r"\d+", text))
    if digit_groups < 2:
        problems.append("only %d digit group(s), winner rule needs >=2 specifics" % digit_groups)
    beats = sum(text.count(ch) for ch in SENTENCE_TERMINATORS)
    if not (2 <= beats <= 4):
        problems.append("beats %d outside 2-4" % beats)
    return problems


def resolve_output_dir():
    """MAKEFUN_OUTPUT_DIR wins; else /output if it exists; else ./out."""
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "out")


def verify_written(path, expected):
    """Read the file back and re-run the gate on the bytes on disk.

    Catches encoding or newline surprises in the grader sandbox: the file
    must be byte-identical to the validated text and pass the gate itself.
    """
    with open(path, "rb") as fh:
        raw = fh.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return ["written file is not valid UTF-8"]
    problems = []
    if text != expected:
        problems.append("written bytes differ from validated text")
    problems.extend(gate_check(text))
    return problems


def main():
    problems = gate_check(ENTRY)
    if problems:
        for problem in problems:
            print("gate FAILED: %s" % problem, file=sys.stderr)
        return 1
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY)
    written_problems = verify_written(out_path, ENTRY)
    if written_problems:
        for problem in written_problems:
            print("verify FAILED: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%d chars, %d words)" % (out_path, len(ENTRY), len(ENTRY.split())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
