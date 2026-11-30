#!/usr/bin/env python3
"""One-line Friday afternoon alibi entry for the make.fun $2 bounty.

Writes the alibi to /output/entry.txt, deterministically, then validates
it against the scorer's gate (one non-blank line, 1 to 160 characters).
Python 3.13, standard library only.
"""

import os

ALIBI = "I only broke the office coffee machine because it kept asking me to prove I'm not a robot, and at 4pm on a Friday, honestly, neither of us was sure anymore."

OUTPUT_PATH = "/output/entry.txt"


def main() -> None:
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(ALIBI + "\n")
    # Self-check against the scorer's gate: UTF-8, one non-blank line,
    # 1 to 160 characters. Fail loudly instead of shipping a bad entry.
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        text = f.read()
    body = text.rstrip("\n")
    if not body or "\n" in body or not 1 <= len(body) <= 160:
        raise SystemExit("entry.txt failed the 1-line, 1-160 char gate")
    print(f"wrote {OUTPUT_PATH} ({len(body)} chars)")


if __name__ == "__main__":
    main()
