#!/usr/bin/env python3
"""summarize.py FILE...: per scope sampled by sample.py or pi_start.py, its samples, how long it
was watched, its largest memory.current, and the seconds from its first sample until memory.current
first reached 50%, 75% and 90% of that largest; one row each, a Markdown table."""

import json
import sys
from collections import defaultdict

MIB = 1 << 20


def main() -> None:
    by: dict[str, list[tuple[float, int]]] = defaultdict(list)
    for name in sys.argv[1:]:
        with open(name) as f:  # noqa: PTH123
            for line in f:
                x = json.loads(line)
                by[x["unit"]].append((float(x["t"]), int(x["current"])))
    print("| scope | samples | watched s | largest current MiB | s to 50% | s to 75% | s to 90% |")  # noqa: T201
    print("| --- | --- | --- | --- | --- | --- | --- |")  # noqa: T201
    for unit, v in sorted(by.items()):
        top = max(c for _, c in v)
        reach = [next(t for t, c in v if c >= share * top) for share in (0.5, 0.75, 0.9)]
        row = [unit, len(v), v[-1][0], f"{top / MIB:.0f}", *reach]
        print("| " + " | ".join(str(x) for x in row) + " |")  # noqa: T201


if __name__ == "__main__":
    main()
