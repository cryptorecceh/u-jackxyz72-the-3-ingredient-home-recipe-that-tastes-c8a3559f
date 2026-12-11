#!/usr/bin/env python3
"""Write one 3-ingredient recipe line to /output/entry.txt.

Pure Python standard library, no network, no clock, deterministic.
Run:  python3 main.py [--check]

The line (159 characters, one line): a broccoli recipe whose trick is
roasting cut-side down, untouched, for 12 minutes, then pressing the
hot cut face into parmesan so it sets into a crisp cheese crust,
finished with lemon zest.

The self-audit (--check) also rejects leading/trailing whitespace and
double spaces: either would waste characters in a 160-character budget
or make the line look sloppy to a judge.
"""

import argparse
import os
import sys

RECIPE = ("1 broccoli, 40g parmesan, 1 lemon: roast cut-side down, "
          "untouched, 12 minutes, press cut face into parmesan, zest "
          "lemon \u2014 crisp cheese crust, steakhouse smell.")

# Every element the brief requires, checked by --check.
REQUIRED = [
    "broccoli",                    # ingredient 1, exact
    "40g parmesan",                # ingredient 2, exact amount
    "1 lemon",                     # ingredient 3, exact amount
    "cut-side down",               # the trick: exact position
    "untouched",                   # the trick: do not move it
    "12 minutes",                  # the trick: exact time
    "press cut face into parmesan",  # the trick: parmesan crust
    "zest lemon",                  # the finish
    "steakhouse",                  # the fine-dining result
]


def output_path():
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(base, "entry.txt")


def check(text):
    """Self-audit: gate (1-160 chars, one line, UTF-8, not blank)."""
    problems = []
    if not 1 <= len(text) <= 160:
        problems.append("length %d outside 1-160" % len(text))
    if not text.strip():
        problems.append("text is only whitespace")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "  " in text:
        problems.append("double space")
    if "\n" in text or "\r" in text:
        problems.append("text is not one line")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("not UTF-8: %s" % exc)
    lowered = text.lower()
    for needle in REQUIRED:
        if needle.lower() not in lowered:
            problems.append("missing element: %r" % needle)
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the 3-ingredient recipe line to entry.txt.")
    parser.add_argument(
        "--check", action="store_true",
        help="audit the recipe line (length, line, elements) and exit")
    args = parser.parse_args(argv)

    problems = check(RECIPE)
    if args.check:
        print("characters: %d" % len(RECIPE))
        print("bytes: %d" % len(RECIPE.encode("utf-8")))
        print("lines: %d" % (RECIPE.count("\n") + 1))
        print("elements required: %d, missing: %d"
              % (len(REQUIRED), len([p for p in problems
                                     if p.startswith("missing")])))
        if problems:
            for problem in problems:
                print("FAIL: %s" % problem)
            return 1
        print("check: OK")
        return 0
    if problems:
        for problem in problems:
            print("error: %s" % problem, file=sys.stderr)
        return 1

    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(RECIPE)
    print("wrote %s (%d characters)" % (path, len(RECIPE)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
