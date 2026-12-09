import threading
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Greeting:
    name: str
    text: str


def greet(name: str) -> Greeting:
    clean = name.strip()
    if not clean:
        msg = "name must not be empty"
        raise ValueError(msg)
    return Greeting(name=clean, text=f"Hello, {clean}")


def record(greeting: Greeting, log: Path) -> None:
    """Append the greeting's text to the log, off the caller's thread so a slow disk never
    holds up the reply."""

    def append() -> None:
        with log.open("a", encoding="utf-8") as out:
            out.write(greeting.text + "\n")

    threading.Thread(target=append).start()
