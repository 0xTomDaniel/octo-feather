"""The gate run's own state folder (quality #recipes-tests-own-state,
#acceptance-gate-tests-own-logs; #1907), a pytest plugin `just check-tests` loads (`-p
tests.gate.own_state`), beside heavy_slot.py.

Whatever an item runs keeps its state in a folder made for this gate run, never the caller's: from
the start of each item to its end (its setup, call and teardown: pytest_runtest_protocol), in the
process running it (an xdist worker, or pytest itself without xdist), XDG_STATE_HOME names STATE,
an empty dir the run's controller makes under its TMPDIR (the run's scratch root) before any worker
starts and removes after the run (xdist's workers are told it in their workerinput). Every command
an item starts inherits it, so octo-feather-state and every kit command finding the factory's state
by ${XDG_STATE_HOME:-~/.local/state} (the check log, the scratch logs, the slot files, the lane
records, the inbox and director log) finds STATE: a careless test, one setting no state folder, is
covered without knowing it. A test setting its own keeps its own.

The run's own lines still go to the caller's state folder, as they are written outside its items:
its trend line (conftest.py, at the session's finish; under `octo-feather-gate full`, that command,
around the run), its peak and memory lines (octo-feather-scratch run, around check-tests), its slot
and fast-run turn (heavy_slot.py, as the run counts its items and as its static checks report). The
reports of an item are logged with the caller's value back (pytest_runtest_logreport), so a run
without xdist, whose reports heavy_slot.py asks the slot from, asks it where it did before. A gate
an item runs (a nested run) is itself an item's command: its own lines go to the outer run's
STATE, and its items' to a STATE of its own.

What it misses: a test that unsets XDG_STATE_HOME and keeps the caller's HOME (none does today:
each that unsets it sets a HOME of its own); a changed item over its CPU budget measured again alone
(conftest.py, _CpuShown.again), a pytest of its own that loads no -p plugin. Kit-only, not in
conftest.py: the kit's items are the ones that run the factory's commands, and conftest.py is the
templates' byte copy (scripts/check-templates, COPIES).
"""

from __future__ import annotations

import functools
import os
import shutil
import tempfile
from typing import TYPE_CHECKING, Protocol

import pytest

if TYPE_CHECKING:
    from collections.abc import Generator

HOME = "XDG_STATE_HOME"
GIVEN = "octo_feather_gate_state"  # STATE, in each xdist worker's workerinput
_state: list[str] = []  # this process's STATE, once known
_caller: list[str | None] = []  # the caller's XDG_STATE_HOME (None: unset), read at configure


class _Node(Protocol):  # what pytest_configure_node reads of xdist's WorkerController
    workerinput: dict[str, object]


def _put(value: str | None) -> None:
    if value is None:
        os.environ.pop(HOME, None)
    else:
        os.environ[HOME] = value


def pytest_configure(config: pytest.Config) -> None:
    _caller.append(os.environ.get(HOME))
    given = getattr(config, "workerinput", {}).get(GIVEN)
    if isinstance(given, str):
        _state.append(given)
    elif not hasattr(config, "workerinput") and not config.getoption("collectonly"):
        d = tempfile.mkdtemp(prefix="gate-state-")
        _state.append(d)
        config.add_cleanup(functools.partial(shutil.rmtree, d, ignore_errors=True))


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node: _Node) -> None:
    if _state:
        node.workerinput[GIVEN] = _state[0]


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item: pytest.Item) -> Generator[None, object, object]:  # noqa: ARG001
    if not _state:
        return (yield)
    was = os.environ.get(HOME)
    _put(_state[0])
    try:
        return (yield)
    finally:
        _put(was)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_logreport(report: pytest.TestReport) -> Generator[None, None, None]:  # noqa: ARG001
    was = os.environ.get(HOME)
    _put(_caller[0] if _caller else was)
    try:
        return (yield)
    finally:
        _put(was)
