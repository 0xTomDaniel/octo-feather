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

A changed item over its CPU budget, measured again alone in a pytest of its own after the run
(conftest.py, _CpuShown.again: the same root and environment, no -p argument), loads this plugin
too: at the session's finish, before conftest.py's plugin measures again, the controller adds this
module to PYTEST_PLUGINS (pytest's own variable for plugins to load), which that pytest inherits,
and PLUGINS_WAS, JSON of its value before (null: unset); both go back at the run's end. A pytest
started so (PLUGINS_WAS set) puts PYTEST_PLUGINS back to that value and drops PLUGINS_WAS as it
configures, before any item: its item gets the environment it had in the first run, its STATE
aside (a pytest the item starts in a repo without this module loads no plugin it cannot import).
So that run's item runs in a STATE of its own, and that run writes no line of its own
(GATE_CPU_AGAIN: conftest.py).

What it misses: a test that unsets XDG_STATE_HOME and keeps the caller's HOME (none does today:
each that unsets it sets a HOME of its own). Kit-only, not in
conftest.py: the kit's items are the ones that run the factory's commands, and conftest.py is the
templates' byte copy (scripts/check-templates, COPIES).
"""

from __future__ import annotations

import functools
import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol, cast

import pytest

if TYPE_CHECKING:
    from collections.abc import Generator

HOME = "XDG_STATE_HOME"
GIVEN = "octo_feather_gate_state"  # STATE, in each xdist worker's workerinput
PLUGINS = "PYTEST_PLUGINS"  # pytest's own: the again run loads this module from it
PLUGINS_WAS = "OCTO_FEATHER_GATE_PLUGINS_WAS"  # PYTEST_PLUGINS before this module was added (JSON)


@dataclass
class _Run:
    """This process's view: the caller's XDG_STATE_HOME (None: unset), read at configure; STATE once
    known (None: no item runs here); whether the controller set PYTEST_PLUGINS, and its value
    before (None: unset)."""

    caller: str | None = None
    state: str | None = None
    plugins_set: bool = False
    plugins_before: str | None = None


_run = _Run()


class _Node(Protocol):  # what pytest_configure_node reads of xdist's WorkerController
    workerinput: dict[str, object]


def _put(name: str, value: str | None) -> None:
    if value is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = value


def pytest_configure(config: pytest.Config) -> None:
    if (was := os.environ.pop(PLUGINS_WAS, None)) is not None:  # loaded by PYTEST_PLUGINS: put back
        before = cast("object", json.loads(was))
        _put(PLUGINS, before if isinstance(before, str) else None)
    _run.caller = os.environ.get(HOME)
    worker = cast("dict[str, object] | None", getattr(config, "workerinput", None))
    if worker is not None:
        given = worker.get(GIVEN)
        _run.state = given if isinstance(given, str) else None
    elif not config.getoption("collectonly"):
        _run.state = tempfile.mkdtemp(prefix="gate-state-")
        config.add_cleanup(functools.partial(shutil.rmtree, _run.state, ignore_errors=True))


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node: _Node) -> None:
    if _run.state is not None:
        node.workerinput[GIVEN] = _run.state


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item: pytest.Item) -> Generator[None, object, object]:  # noqa: ARG001
    if _run.state is None:
        return (yield)
    was = os.environ.get(HOME)
    _put(HOME, _run.state)
    try:
        return (yield)
    finally:
        _put(HOME, was)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_logreport(report: pytest.TestReport) -> Generator[None, None, None]:  # noqa: ARG001
    was = os.environ.get(HOME)
    _put(HOME, _run.caller)
    try:
        return (yield)
    finally:
        _put(HOME, was)


@pytest.hookimpl(tryfirst=True)  # before conftest.py's CPU budget measures an item again
def pytest_sessionfinish(session: pytest.Session) -> None:
    if hasattr(session.config, "workerinput") or _run.state is None:
        return
    _run.plugins_set, _run.plugins_before = True, os.environ.get(PLUGINS)
    _put(PLUGINS, ",".join([*filter(None, (_run.plugins_before or "").split(",")), __name__]))
    _put(PLUGINS_WAS, json.dumps(_run.plugins_before))


def pytest_unconfigure(config: pytest.Config) -> None:  # noqa: ARG001
    if _run.plugins_set:
        _put(PLUGINS, _run.plugins_before)
        _put(PLUGINS_WAS, None)
        _run.plugins_set = False
