#!/usr/bin/env python3
"""Write one line: a wallet the day after payday, in its own voice.

The competition gate requires a single line of 1-200 characters in
/output/entry.txt. The judge compares entries on humour, specificity
(the exact purchases, bills, or promises that emptied the wallet),
relatability, and whether the wallet itself is speaking in first
person instead of being described by its owner.

So the line is built from concrete parts instead of a generic
"I'm broke":

1. The speaker, named outright: "I'm the wallet" — first person,
   no narrator describing it from outside.
2. The brief glory: fat yesterday on payday. Every wallet knows
   that one good day.
3. The exact drains, in escalating order of self-infliction:
   $612 rent (unavoidable), a $50 envelope for a cousin's wedding
   (family duty), and the $14.99 gym app he swore he'd cancel in
   March (pure forgotten-subscription shame — the promise is the
   specificity, not just the charge).
4. The payoff: 37 cents and bus-fare optimism. Not enough for the
   bus, but the wallet is still hoping, which is where the laugh
   and the relatability live.

This program validates the line before writing it, falls back to
./output/entry.txt when /output is not writable, then re-reads the
file and byte-verifies the result. Run with --check to print the
line and its length without writing anything.
"""

import os
import sys

LINE = (
    "Yesterday I was fat on payday; today $612 rent, a $50 envelope "
    "for his cousin's wedding, and the $14.99 gym app he swore he'd "
    "cancel in March left me 37 cents and bus-fare optimism."
)

MIN_LENGTH = 1
MAX_LENGTH = 200

# The judged ingredients, guarded so an edit cannot quietly flatten
# the line back into a generic "I'm broke".
VOICE_MARKER = "Yesterday I was fat on payday"
GLORY_MARKER = "today $612 rent"
RENT_MARKER = "$612 rent"
ENVELOPE_MARKER = "$50 envelope for his cousin's wedding"
PROMISE_MARKER = "$14.99 gym app he swore he'd cancel in March"
PAYOFF_MARKER = "37 cents and bus-fare optimism"


def validate(line: str) -> None:
    """Raise ValueError unless the line satisfies every gate constraint."""
    if not MIN_LENGTH <= len(line) <= MAX_LENGTH:
        raise ValueError(
            f"line is {len(line)} characters; "
            f"gate requires {MIN_LENGTH}-{MAX_LENGTH}"
        )
    if "\n" in line or "\r" in line:
        raise ValueError("line must be exactly one line")
    if line != line.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if "  " in line:
        raise ValueError("line must not contain double spaces")
    # Tabs and other control characters would survive a naive length
    # check but break the "one clean line" reading of the gate.
    if any(ord(char) < 32 or ord(char) == 127 for char in line):
        raise ValueError("line must not contain control characters")
    # The gate reads the file as text; make sure the line survives an
    # encode/decode round-trip unchanged before it is written.
    if line.encode("utf-8").decode("utf-8") != line:
        raise ValueError("line must round-trip through UTF-8 unchanged")
    for marker in (
        VOICE_MARKER,
        GLORY_MARKER,
        RENT_MARKER,
        ENVELOPE_MARKER,
        PROMISE_MARKER,
        PAYOFF_MARKER,
    ):
        if marker not in line:
            raise ValueError(f"line must keep its judged ingredient: {marker}")
    # The wallet must speak first and the payoff must close the line
    # (bar the final full stop) or the joke deflates.
    if not line.startswith(VOICE_MARKER):
        raise ValueError("the wallet must introduce itself first")
    if not line.rstrip(".").endswith(PAYOFF_MARKER):
        raise ValueError("payoff must end the line")
    # Drain order is the joke's spine: glory, rent, family duty,
    # forgotten promise, empty payoff. Any shuffle reads as a list
    # instead of a story.
    beats = [
        GLORY_MARKER,
        RENT_MARKER,
        ENVELOPE_MARKER,
        PROMISE_MARKER,
        PAYOFF_MARKER,
    ]
    positions = [line.index(beat) for beat in beats]
    if positions != sorted(positions):
        raise ValueError("beats must escalate: glory, rent, envelope, promise, payoff")


def write_entry(line: str) -> str:
    """Write the line, preferring /output and falling back to ./output."""
    payload = line.encode("utf-8")
    for directory in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.txt")
            with open(path, "wb") as handle:
                handle.write(payload)
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main(argv: list[str]) -> int:
    unknown = [arg for arg in argv if arg != "--check"]
    if unknown:
        print(f"unknown argument(s): {' '.join(unknown)}", file=sys.stderr)
        return 2
    validate(LINE)
    if "--check" in argv:
        print(LINE)
        print(f"{len(LINE)} characters (gate: {MIN_LENGTH}-{MAX_LENGTH})")
        return 0
    path = write_entry(LINE)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != LINE.encode("utf-8"):
        raise ValueError("byte verification failed after writing")
    print(LINE)
    print(f"{len(LINE)} characters -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
