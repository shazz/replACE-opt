#!/usr/bin/env python3
"""Make the faster replACE 0.37 from your own REPLACE.BIN.

    python3 replopt.py REPLACE.BIN                       writes REPLOPT.BIN next to it
    python3 replopt.py REPLACE.BIN --host-port           the careful version: sound through the DMA buffer, as in 0.37
    python3 replopt.py REPLACE.BIN -o OUT.BIN --filter-fix

A patch is a list of steps: [offset, length] copies bytes from your REPLACE.BIN, a hex string adds new ones. The checksum of the input
and of the result are checked, so a wrong version is refused and a good result is bit for bit the one that was measured.
Python 3.9 or later, nothing else needed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

PATCHES = Path(__file__).resolve().parent / "patches"
NORMAL, HOST_PORT, FILTER_FIX = "replopt-0.37.json", "replopt-0.37-host.json", "replopt-0.37-filterfix.json"


class PatchError(Exception):
    """The input or the patch is not what it has to be; the message says why."""


def sha256(data: bytes) -> str:
    """The SHA-256 of data as hex."""
    return hashlib.sha256(data).hexdigest()


def apply_steps(source: bytes, steps: list[list[int] | str]) -> bytes:
    """Build the new file: copies from source and new bytes, in order."""
    out = bytearray()
    for step in steps:
        if isinstance(step, str):
            out += bytes.fromhex(step)
            continue
        offset, length = step
        if offset < 0 or length <= 0 or offset + length > len(source):
            raise PatchError(f"the patch copies {length} bytes at {offset}, outside the file")
        out += source[offset:offset + length]
    return bytes(out)


def make(source: bytes, patch: dict) -> bytes:
    """Check the input, apply the patch, check the result."""
    if sha256(source) != patch["from_sha256"]:
        raise PatchError(f"this is not {patch['from_name']} ({patch['from_size']} bytes); yours has {len(source)} bytes")
    result = apply_steps(source, patch["steps"])
    if sha256(result) != patch["to_sha256"]:
        raise PatchError("the result has a wrong checksum: the patch file is damaged")
    return result


def main(argv: list[str] | None = None) -> int:
    """The command line; returns the exit code."""
    p = argparse.ArgumentParser(description="Make the faster replACE 0.37 from your own REPLACE.BIN.")
    p.add_argument("source", type=Path, help="REPLACE.BIN from the replACE 0.37 package")
    p.add_argument("-o", "--output", type=Path, help="default: REPLOPT.BIN next to the source")
    which = p.add_mutually_exclusive_group()
    which.add_argument("--host-port", dest="patch", action="store_const", const=HOST_PORT, default=NORMAL,
                       help="the careful version: uses no hardware that 0.37 does not use, and leaves the sound in the DMA buffer")
    which.add_argument("--filter-fix", dest="patch", action="store_const", const=FILTER_FIX, help="also repair the filter bug (other sound in some songs with samples, see README)")
    a = p.parse_args(argv)
    out = a.output or a.source.with_name("REPLOPT.BIN")
    try:
        if out.resolve() == a.source.resolve():
            raise PatchError("the output would replace your original")
        patch = json.loads((PATCHES / a.patch).read_text())
        result = make(a.source.read_bytes(), patch)
        out.write_bytes(result)
    except (OSError, PatchError, ValueError) as e:
        print(f"replopt: {e}", file=sys.stderr)
        return 1
    print(f"{out}: {len(result)} bytes, checksum right")
    return 0


if __name__ == "__main__":
    sys.exit(main())
