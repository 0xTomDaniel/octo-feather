import sys
from pathlib import Path

NOTES = Path("notes.txt")


def main(argv: list[str]) -> int:
    if argv[:1] == ["list"] and len(argv) == 1:
        sys.stdout.write(NOTES.read_text() if NOTES.exists() else "")
        return 0
    if argv[:1] == ["save"] and len(argv) == 2:
        with NOTES.open("a") as f:
            f.write(argv[1] + "\n")
        return 0
    print("usage: notes.py save TEXT | list", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
