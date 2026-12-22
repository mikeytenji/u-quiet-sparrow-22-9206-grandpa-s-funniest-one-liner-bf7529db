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


def validate(text):
    if not 1 <= len(text) <= 200:
        raise ValueError("entry length must be 1-200 characters")
    if len(text) != EXPECTED_LENGTH:
        raise ValueError("entry length is pinned at 149 characters")
    if chr(10) in text or chr(13) in text:
        raise ValueError("entry must be a single line")
    for char in text:
        code = ord(char)
        if code < 32 or code > 126:
            raise ValueError("entry must be printable ASCII only")
    if text != text.strip():
        raise ValueError("entry must not have edge spaces")
    if "  " in text:
        raise ValueError("entry must not have double spaces")
    if not text.startswith("Danny,"):
        raise ValueError("entry must start with Danny,")
    if not text.endswith("-Grandpa"):
        raise ValueError("entry must end with -Grandpa")
    position = 0
    for beat in BEATS:
        found = text.find(beat, position)
        if found < 0:
            raise ValueError("missing or out-of-order beat: " + beat)
        position = found + len(beat)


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
    print("wrote " + str(target) + " (" + str(len(payload)) + " bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
