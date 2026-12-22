"""Grandpa one-liner grace rescue entry writer.

Writes the exact entry text to entry.txt in the output directory,
with no trailing newline, then reads it back byte-for-byte.
"""

import os
import sys
from pathlib import Path

ENTRY = (
    "Danny, I ate the last two cookies and blamed the dog. "
    "He got a bath, I got guilt, and your grandmother got a camera. "
    "We're all serving time. -Grandpa"
)

EXPECTED_LENGTH = 149

# Printable ASCII bounds, checked by code point so no control bytes,
# tabs, or non-ASCII punctuation can ever slip into the shipped line.
MIN_CODE_POINT = 32
MAX_CODE_POINT = 126
# Characters that would break the one-line contract if present anywhere.
FORBIDDEN_CODE_POINTS = (9, 10, 13, 127)

# Story beats in order. The camera beat is the twist: Grandma does not
# punish the cookie theft, she installs surveillance for the framing,
# which is why the closer can sentence the whole house at once.
BEATS = (
    "Danny,",
    "I ate the last two cookies",
    "blamed the dog",
    "He got a bath",
    "I got guilt",
    "your grandmother got a camera",
    "We're all serving time.",
    "-Grandpa",
)


def validate_code_points(text):
    # One pass, code point by code point: reject line breaks and tabs
    # first (they break the single-line rule), then anything outside
    # printable ASCII. No escape sequences are used anywhere here;
    # chr() and ord() keep the checks explicit and byte-safe.
    for char in text:
        code = ord(char)
        if code in FORBIDDEN_CODE_POINTS:
            raise ValueError("entry must be a single line, code " + str(code))
        if code < MIN_CODE_POINT or code > MAX_CODE_POINT:
            raise ValueError("entry must be printable ASCII only")


def validate_beats(text):
    # Each beat earns its place: the named greeting makes it a real
    # text, the confession sets the crime, blaming the dog is the
    # grandpa move, bath/guilt/camera is the escalating bill, and
    # "serving time" plus the signature closes the joke. Order is
    # checked with a moving cursor so a shuffled line cannot pass.
    position = 0
    for beat in BEATS:
        found = text.find(beat, position)
        if found < 0:
            raise ValueError("missing or out-of-order beat: " + beat)
        position = found + len(beat)


def validate(text):
    if not 1 <= len(text) <= 200:
        raise ValueError("entry length must be 1-200 characters")
    if len(text) != EXPECTED_LENGTH:
        raise ValueError("entry length is pinned at 149 characters")
    validate_code_points(text)
    if text != text.strip():
        raise ValueError("entry must not have edge spaces")
    if "  " in text:
        raise ValueError("entry must not have double spaces")
    if not text.startswith("Danny,"):
        raise ValueError("entry must start with Danny,")
    if not text.endswith("-Grandpa"):
        raise ValueError("entry must end with -Grandpa")
    validate_beats(text)


def output_dir():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if raw:
        candidate = Path(raw)
        if candidate.is_absolute():
            return candidate
        base = os.environ.get("MAKEFUN_BOT_DIR", "")
        root = Path(base) if base else Path.cwd()
        return root / candidate
    return Path("/output")


def main():
    validate(ENTRY)
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.txt"
    payload = ENTRY.encode("ascii")
    with open(target, "wb") as handle:
        handle.write(payload)
    with open(target, "rb") as handle:
        read_back = handle.read()
    if read_back != payload:
        raise ValueError("read-back mismatch: entry.txt is not byte-for-byte")
    if len(read_back) != EXPECTED_LENGTH:
        raise ValueError("read-back length is not the pinned 149 bytes")
    if read_back.endswith(chr(10).encode("ascii")):
        raise ValueError("entry.txt must not end with a newline")
    print("wrote " + str(target) + " (" + str(len(payload)) + " bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
