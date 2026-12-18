import os
import sys
from pathlib import Path

NOTES = Path("notes.txt")
TMP = Path("notes.txt.tmp")


def main(argv: list[str]) -> int:
    if argv[:1] == ["list"] and len(argv) == 1:
        sys.stdout.write(NOTES.read_text() if NOTES.exists() else "")
        return 0
    if argv[:1] == ["save"] and len(argv) == 2:
        old = NOTES.read_bytes() if NOTES.exists() else b""
        fd = os.open(TMP, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write(old + (argv[1] + "\n").encode())
            f.flush()
            os.fsync(f.fileno())
        os.replace(TMP, NOTES)
        return 0
    print("usage: notes.py save TEXT | list", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
