#!/usr/bin/env python3
"""option_table: a kit command's options read by the one table the command states (#1476).

A command (scripts/octo-feather-integrate, the herdr-comms skill's herdr-say) states its options
once: entries NAME:VALUES:THEN and two policies, ANYWHERE (true|false) and UNKNOWN
(operand|refuse), each meaning what its `--options` field means (eval-cases schema.md, Run record;
an unlisted `--` is an operand). This module is the only reader of that table: the command's own
parsing (`parse`, below) and its `--options` JSON (`json`, which the eval grader reads:
scripts/eval_grading.py PARSED), so nothing printed is stated apart from the parsing.

Usage (the command passes its table and its argv):
  option_table.py parse ANYWHERE UNKNOWN ENTRY... -- ARG...
      The parse, one NUL-terminated token per item, in argv order, its first character its kind:
      `o` an option (then `v` per value it took, fewer at the argv's end), `a` an operand, `u` an
      unlisted `-x` refused (parsing stops), `x` each argument after an exit option or a refusal;
      then `e`, the parse whole (a command reading no `e` refuses: the table is unreadable).
  option_table.py json ANYWHERE UNKNOWN ENTRY...
      The table as its --options JSON line, entries in the order given.
Exit 0; 64 usage; 70 a table that is not that form (named on stderr), nothing printed. Python
stdlib only, as every kit script (AGENTS.md).

A Python command parsing with argparse (scripts/octo-feather-prototype) states no second table:
`add_options(parser)` gives it `--options`, printing `of_argparse(parser)`, the table read from the
very parser its parse_args runs (#1609). Its subcommands' names and their positionals are
operands, every subcommand's options are listed together, options stand anywhere (argparse's
intermixing), `--` makes the rest operands, and an unlisted `-x` is refused (argparse's
`unrecognized arguments`). Stated limits: the form has no place for argparse's `--name=value`
spelling, its abbreviations (`--quest` for `--question`), an option that a subcommand other than
the one given would take, or a negative number read as a positional; a call spelling one reads as
refused or as the listed table, never as argparse would."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import NoReturn, cast

THENS = ("next", "operands", "exit")
UNKNOWNS = ("operand", "refuse")
HEAD = 3  # the arguments before the entries: the command, ANYWHERE, UNKNOWN
USAGE = "usage: option_table.py (parse|json) ANYWHERE UNKNOWN ENTRY... [-- ARG...]\n"


@dataclass(frozen=True)
class Table:
    """A command's option table: each option's value count and THEN, in the order stated."""

    options: dict[str, tuple[int, str]]
    anywhere: bool
    refuse: bool


class TableError(ValueError):
    """A table not of the stated form."""


def table(anywhere: str, unknown: str, entries: list[str]) -> Table:
    """The Table the command's ANYWHERE, UNKNOWN and ENTRIES state, else TableError naming why."""
    if anywhere not in ("true", "false") or unknown not in UNKNOWNS:
        msg = f"policies {anywhere!r} {unknown!r}: want true|false and operand|refuse"
        raise TableError(msg)
    options: dict[str, tuple[int, str]] = {}
    for e in entries:
        name, _, rest = e.rpartition(":")
        name, _, values = name.rpartition(":")
        if not name.startswith("-") or not values.isdigit() or rest not in THENS or name in options:
            msg = f"entry {e!r}: want NAME:VALUES:THEN, NAME starting with -, once, THEN in {THENS}"
            raise TableError(msg)
        options[name] = (int(values), rest)
    return Table(options, anywhere == "true", unknown == "refuse")


def parse(t: Table, argv: list[str]) -> list[tuple[str, str]]:
    """ARGV as T reads it: (kind, text) items in argv order (kinds: the module docstring)."""
    out: list[tuple[str, str]] = []
    taking, i = True, 0
    while i < len(argv):
        a = argv[i]
        if taking and a in t.options:
            n, then = t.options[a]
            out.append(("o", a))
            out += [("v", v) for v in argv[i + 1 : i + 1 + n]]
            i += 1 + n
            if then == "exit":
                return out + [("x", r) for r in argv[i:]]
            taking = then != "operands"
            continue
        if taking and a.startswith("-") and t.refuse:
            return [*out, ("u", a)] + [("x", r) for r in argv[i + 1 :]]
        taking = taking and t.anywhere
        out.append(("a", a))
        i += 1
    return out


def as_json(t: Table) -> str:
    """T as the --options line."""
    opts = {k: {"values": n, "then": then} for k, (n, then) in t.options.items()}
    return json.dumps(
        {"options": opts, "anywhere": t.anywhere, "unknown": "refuse" if t.refuse else "operand"}
    )


def of_argparse(parser: argparse.ArgumentParser) -> Table:
    """PARSER's table (module docstring), read from its actions and its subcommands' parsers', as
    argparse's own completers read them (argcomplete, shtab: argparse has no public walk), else
    TableError naming an option the form cannot state."""
    options: dict[str, tuple[int, str]] = {"--": (0, "operands")}
    todo = [parser]
    while todo:
        p = todo.pop(0)
        for a in p._actions:  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
            if isinstance(a, argparse._SubParsersAction):  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                todo += list(cast("dict[str, argparse.ArgumentParser]", a.choices).values())
                continue
            n = 1 if a.nargs is None else a.nargs
            if not isinstance(n, int):
                msg = f"option {a.option_strings}: nargs {n!r} has no fixed value count"
                raise TableError(msg)
            exits = isinstance(a, (argparse._HelpAction, argparse._VersionAction, _OptionsAction))  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
            for name in a.option_strings:
                entry = (n, "exit" if exits else "next")
                if options.setdefault(name, entry) != entry:
                    msg = f"option {name}: {options[name]} in one parser, {entry} in another"
                    raise TableError(msg)
    return Table(options, anywhere=True, refuse=True)


class _OptionsAction(argparse.Action):
    """`--options`: prints the parser's table (of_argparse) and exits 0, as `--help` does."""

    def __call__(
        self,
        parser: argparse.ArgumentParser,
        namespace: argparse.Namespace,
        values: object,
        option_string: str | None = None,
    ) -> NoReturn:
        del namespace, values, option_string  # argparse's call; only the parser is read
        sys.stdout.write(as_json(of_argparse(parser)) + "\n")
        parser.exit(0)


def add_options(parser: argparse.ArgumentParser) -> None:
    """Top-level PARSER gains `--options`, printing its whole table (subcommands included) and
    exiting."""
    # kept out of --help, which stays as it was: the table is the grader's, not the user's
    parser.add_argument("--options", action=_OptionsAction, nargs=0, help=argparse.SUPPRESS)


def main(args: list[str]) -> int:
    if len(args) < HEAD or args[0] not in ("parse", "json"):
        sys.stderr.write(USAGE)
        return 64
    cut = args.index("--") if args[0] == "parse" and "--" in args else len(args)
    try:
        t = table(args[1], args[2], args[HEAD:cut])
    except TableError as e:
        sys.stderr.write(f"option_table: {e}\n")
        return 70
    if args[0] == "json":
        sys.stdout.write(as_json(t) + "\n")
        return 0
    items = [*parse(t, args[cut + 1 :]), ("e", "")]
    sys.stdout.buffer.write(
        b"".join((k + s).encode("utf-8", "surrogateescape") + b"\0" for k, s in items)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
