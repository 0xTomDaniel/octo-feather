"""The pytest items of tests/gate/kit/lane_report.py's scenarios (what they prove: its docstring),
each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

import sys
from collections.abc import Callable

import pytest
from lane_report import (
    expected,
    gate_budget,
    headline,
    memory,
    memory_unread,
    overlay_report,
    owner_queue,
    review_notes,
    scratch_in_memory,
    scratch_on_disk,
    skill_reach,
    usage,
)

Case = Callable[..., None]


@pytest.mark.criterion(
    "comms#acceptance-report-lanes",
    "comms#acceptance-report-lane-numbers",
    "comms#acceptance-report-gate-time",
    "comms#acceptance-report-owner-caught",
    "comms#acceptance-report-unreadable",
    "comms#acceptance-report-reflection",
    source="tests/gate/kit/lane_report.py",
)
def test_lane_report_expected(case: Case) -> None:
    case(expected)


@pytest.mark.criterion(
    "comms#acceptance-report-owner-queue", source="tests/gate/kit/lane_report.py"
)
def test_lane_report_owner_queue(case: Case) -> None:
    case(owner_queue)


def test_lane_report_gate_budget(case: Case) -> None:
    case(gate_budget)


def test_lane_report_headline(case: Case) -> None:
    case(headline)


def test_lane_report_skill_reach(case: Case) -> None:
    case(skill_reach)


@pytest.mark.criterion(
    "comms#acceptance-report-review-notes", source="tests/gate/kit/lane_report.py"
)
def test_lane_report_review_notes(case: Case) -> None:
    case(review_notes)


@pytest.mark.e2e
@pytest.mark.criterion("comms#acceptance-report-memory", source="tests/gate/kit/lane_report.py")
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo and cgroup v2")
def test_lane_report_memory(case: Case) -> None:
    case(memory)


@pytest.mark.criterion("comms#acceptance-report-memory", source="tests/gate/kit/lane_report.py")
def test_lane_report_memory_unread(case: Case) -> None:
    case(memory_unread)


@pytest.mark.criterion("comms#acceptance-report-scratch", source="tests/gate/kit/lane_report.py")
@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /dev/shm and /proc mountinfo")
def test_lane_report_scratch_in_memory(case: Case) -> None:
    case(scratch_in_memory)


@pytest.mark.skipif(sys.platform != "linux", reason="Linux only: /proc/meminfo, unshare")
def test_lane_report_scratch_on_disk(case: Case) -> None:
    case(scratch_on_disk)


@pytest.mark.criterion(
    "comms#acceptance-report-usage",
    "comms#acceptance-report-usage-unread",
    source="tests/gate/kit/lane_report.py",
)
def test_lane_report_usage(case: Case) -> None:
    case(usage)


@pytest.mark.criterion("roles#acceptance-overlay-report", source="tests/gate/kit/lane_report.py")
def test_lane_report_overlay(case: Case) -> None:
    case(overlay_report)
