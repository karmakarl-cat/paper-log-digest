"""Summarize Paper and vanilla Java Edition server logs without quoting messages."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import sys
from typing import Iterable


ENTRY = re.compile(r"^\[\d{2}:\d{2}:\d{2}\] \[[^\]/]+/(INFO|WARN|ERROR|FATAL|DEBUG|TRACE)\]: (.*)$")
EVENTS = {
    "tick_overruns": re.compile(r"^Can't keep up!"),
    "joins": re.compile(r"^[A-Za-z0-9_]{1,16} joined the game$"),
    "leaves": re.compile(r"^[A-Za-z0-9_]{1,16} left the game$"),
    "startup_completed": re.compile(r'^Done \([\d.]+s\)! For help'),
    "shutdown": re.compile(r"^Stopping server$"),
}


def summarize(lines: Iterable[str]) -> dict:
    levels = Counter()
    events = Counter({name: 0 for name in EVENTS})
    ignored = 0
    for line in lines:
        match = ENTRY.match(line)
        if not match:
            ignored += 1
            continue
        level, message = match.groups()
        levels[level] += 1
        if level in {"INFO", "WARN"}:
            for name, pattern in EVENTS.items():
                if pattern.search(message):
                    events[name] += 1
    return {"levels": dict(levels), "events": dict(events), "unparsed_lines": ignored}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", help="Plain UTF-8 log, .gz archive, or - for stdin")
    args = parser.parse_args()
    try:
        if args.log == "-":
            report = summarize(sys.stdin)
        else:
            path = Path(args.log)
            open_log = gzip.open if path.suffix.lower() == ".gz" else open
            with open_log(path, "rt", encoding="utf-8-sig", errors="replace") as source:
                report = summarize(source)
    except (OSError, EOFError):
        print("paper-log-digest: could not read log", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
