#!/usr/bin/env python3
"""Two Drops Left: the passive-aggressive coffee machine note.

Pure-standard-library program that prints one hilariously polite,
passive-aggressive line for taping to the shared coffee machine
after someone left two drops in the pot, and writes that exact line
to ``entry.txt``. The note is validated against the competition
gate (UTF-8 text, 1-180 characters, one line) and the brief (it must
thank the culprit, mention the two drops, and land its polite sting
-- the fresh pot is for everyone else, the culprit keeps both drops)
before anything is written, and the written file is read back and
compared verbatim.

Pass ``--check`` to validate and report the character count without
writing anything; ``--quiet`` (or ``MAKEFUN_QUIET=1``) skips the
little brewing animation.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default
        ``/output``; created if missing).
    MAKEFUN_QUIET: ``1``/``true``/``yes`` skips the animation.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 180  # competition gate: entry.txt must be 1-180 characters

# The joke in three beats: gratitude, the two drops reframed as
# modern art, and the sting -- a fresh pot for everyone else while
# the culprit's saved share is named outright: both drops.
NOTE = (
    "Thanks to whoever left two drops: I've framed them as modern "
    "art titled 'Someone Else Will Brew,' made a fresh pot for "
    "everyone else, and saved you your share: both drops. ☕"
)

# (step text, pause after printing it) -- finding the pot, framing
# the evidence, brewing for everyone else, taping up the note.
STEPS = (
    ("Arriving at the coffee machine, mug in hand...", 0.3),
    ("Tilting the pot. Two drops. Two.", 0.4),
    ("Framing the drops as modern art...", 0.35),
    ("Brewing a fresh pot for everyone else...", 0.4),
    ("Taping the note to the machine, perfectly level...", 0.45),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {
        "1", "true", "yes",
    }


def validate_entry() -> int:
    """Check NOTE against the gate and brief; return its length.

    Fails fast (before any file is written) if the line is empty,
    over the limit, padded, multi-line, or if any beat of the joke
    -- the thanks, the two drops, the framed artwork, the fresh pot
    for everyone else, the artist's share -- has been edited out.
    """
    problems = []
    if not 1 <= len(NOTE) <= MAX_CHARS:
        problems.append(f"{len(NOTE)} characters, gate is 1-{MAX_CHARS}")
    if NOTE != NOTE.strip() or not NOTE.strip():
        problems.append("blank or padded with leading/trailing whitespace")
    if "\n" in NOTE or "\r" in NOTE:
        problems.append("not a single line")
    if "\t" in NOTE or "  " in NOTE or any(ord(ch) < 32 for ch in NOTE):
        problems.append("tab, double space, or control character")
    for fragment in ("Thanks", "two drops", "modern art",
                     "Someone Else Will Brew", "fresh pot",
                     "everyone else", "both drops"):
        if fragment not in NOTE:
            problems.append(f"missing required beat: {fragment!r}")
    # Impeccably polite means no shouting: gratitude first, no
    # exclamation mark anywhere, coffee sign-off last.
    if not NOTE.startswith("Thanks") or "!" in NOTE or not NOTE.endswith("☕"):
        problems.append("must open with thanks, never exclaim, end with ☕")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(NOTE)


def write_entry() -> Path:
    """Write NOTE verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty/whitespace MAKEFUN_OUTPUT_DIR means "unset", not a
    # directory literally named with spaces.
    output_dir = Path(
        (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip() or "/output"
    )
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(NOTE, encoding="utf-8")
        if target.read_text(encoding="utf-8") != NOTE:
            print(f"error: {target} does not match the note verbatim",
                  file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}",
              file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the coffee-machine note and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes "
               "(default /output); MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true",
                        help="skip the animation, print only the note")
    parser.add_argument("--check", action="store_true",
                        help="validate the note and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] Note taped. Smile: polite. Sting: delivered.", flush=True)
        print()
    print(f'☕ "{NOTE}"')
    write_entry()


if __name__ == "__main__":
    main()
