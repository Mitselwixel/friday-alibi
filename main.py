#!/usr/bin/env python3
"""One-line Friday afternoon alibi entry for the make.fun $2 bounty.

Writes the alibi to /output/entry.txt (or the path given with
--output), deterministically, then validates it against the scorer's
gate (one non-blank line, 1 to 160 characters). An optional --input
file can supply a different alibi line instead of the built-in one.
Python 3.13, standard library only.
"""

import argparse
import hashlib
import os
import sys

ALIBI = "I only broke the office coffee machine because it kept asking me to prove I'm not a robot, and at 4pm on a Friday, honestly, neither of us was sure anymore."

DEFAULT_OUTPUT = "/output/entry.txt"

# sha256 of the exact output bytes (the built-in alibi + trailing newline).
EXPECTED_SHA256 = "35cc262cba666f18fa28bbd549ec33eede5fa08c0f1ba3dcaeb2eaba3ef0a8b2"

# Distinct exit codes so a caller can tell why the run failed.
EXIT_GATE_FAILURE = 2
EXIT_WRITE_FAILURE = 3


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the Friday afternoon alibi entry."
    )
    parser.add_argument(
        "--input",
        default=None,
        help="optional text file to read the alibi line from "
        "(defaults to the built-in line)",
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="path of the entry file to write (default: /output/entry.txt)",
    )
    return parser.parse_args(argv)


def load_alibi(input_path):
    if input_path is None:
        return ALIBI
    with open(input_path, encoding="utf-8") as f:
        lines = [line for line in f.read().splitlines() if line.strip()]
    if len(lines) != 1:
        print(
            f"--input must contain exactly one non-blank line, got {len(lines)}",
            file=sys.stderr,
        )
        return None
    return lines[0]


def main(argv=None) -> int:
    args = parse_args(argv)
    try:
        alibi = load_alibi(args.input)
    except OSError as exc:
        print(f"cannot read --input {args.input}: {exc}", file=sys.stderr)
        return EXIT_WRITE_FAILURE
    if alibi is None:
        return EXIT_GATE_FAILURE
    # Self-check against the scorer's gate: one non-blank line,
    # 1 to 160 characters. Fail loudly instead of shipping a bad entry.
    if not alibi or "\n" in alibi or not 1 <= len(alibi) <= 160:
        print("alibi failed the 1-line, 1-160 char gate", file=sys.stderr)
        return EXIT_GATE_FAILURE
    try:
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            f.write(alibi + "\n")
    except OSError as exc:
        print(f"cannot write {args.output}: {exc}", file=sys.stderr)
        return EXIT_WRITE_FAILURE
    # Re-read the written file and re-check the gate on what is on disk.
    try:
        with open(args.output, "rb") as f:
            written = f.read()
    except OSError as exc:
        print(f"cannot re-read {args.output}: {exc}", file=sys.stderr)
        return EXIT_WRITE_FAILURE
    body = written.decode("utf-8").rstrip("\n")
    if not body or "\n" in body or not 1 <= len(body) <= 160:
        print("entry.txt failed the 1-line, 1-160 char gate", file=sys.stderr)
        return EXIT_GATE_FAILURE
    # Verify the written bytes: their sha256 must match the expected
    # digest of the built-in line (skipped when --input supplied a
    # different line, since its digest is not the built-in one).
    digest = hashlib.sha256(written).hexdigest()
    if args.input is None and digest != EXPECTED_SHA256:
        print(f"sha256 mismatch for {args.output}: {digest}", file=sys.stderr)
        return EXIT_WRITE_FAILURE
    print(f"wrote {args.output} ({len(body)} chars, sha256 {digest[:12]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
