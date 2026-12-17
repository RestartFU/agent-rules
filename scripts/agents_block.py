#!/usr/bin/env python3

import argparse
import re
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "docs/shared-rules.md"
START = b"<!-- agent-rules:start -->"
END = b"<!-- agent-rules:end -->"


def region(data):
    starts = list(re.finditer(rb"^" + START + rb"\r?$", data, re.M))
    ends = list(re.finditer(rb"^" + END + rb"\r?$", data, re.M))
    if not starts and not ends:
        return None
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("expected one matching pair of Agent Rules markers")
    return slice(starts[0].start(), ends[0].end())


def with_rules(data, block, locations):
    newline = b"\r\n" if data.partition(b"\n")[0].endswith(b"\r") else b"\n"
    block = block.replace(b"\n", newline)
    if locations is None:
        separator = newline if data.endswith(b"\n") else newline * 2
        return data + (separator if data else b"") + block + newline
    if data[locations].endswith(b"\r"):
        block += b"\r"
    return data[:locations.start] + block + data[locations.stop:]


def main():
    parser = argparse.ArgumentParser(description="Sync or check shared rules in AGENTS.md or CLAUDE.md.")
    parser.add_argument("command", choices=("sync", "check", "status"))
    parser.add_argument("paths", type=Path, nargs="+")
    args = parser.parse_args()
    source = SOURCE.read_bytes()
    locations = region(source)
    if locations is None:
        parser.error(f"missing rules in {SOURCE}")
    block = source[locations].replace(b"\r\n", b"\n")
    failed = False

    for path in args.paths:
        try:
            data = path.read_bytes()
            locations = region(data)
            expected = with_rules(data, block, locations)
            state = "current" if data == expected else "missing" if locations is None else "different"
            if args.command == "sync" and data != expected:
                path.write_bytes(expected)
                state = "synced"
            print(f"{state} {path}")
            failed |= args.command == "check" and state != "current"
        except (OSError, ValueError) as error:
            print(f"error {path}: {error}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
