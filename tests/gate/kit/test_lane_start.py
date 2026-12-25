"""The pytest items of tests/gate/kit/lane_start.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from lane_start import (
    behind_kit,
    build_context,
    build_context_none,
    exists,
    filed_stopped,
    files,
    head_start,
    help_,
    linear_started,
    refused,
    refused_off_ended,
    rerun,
    settings_bad,
    settings_file,
    settings_head_start,
    settings_logged,
    settings_template,
    started,
    started_off,
    stopped_refused,
    stopped_spawn,
    sub_issue,
    unicode_title,
    unknown_send,
)

Case = Callable[..., None]


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start",
    "issue-lifecycle#acceptance-lane-start-clear",
    "issue-lifecycle#acceptance-lane-start-busy-hour",
    "issue-lifecycle#acceptance-lane-start-parked",
    "roles#acceptance-supervise-layout",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_started(case: Case) -> None:
    case(started)


@pytest.mark.criterion(
    "roles#acceptance-supervise-layout-linear", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_linear_started(case: Case) -> None:
    case(linear_started)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-unread", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_unicode_title(case: Case) -> None:
    case(unicode_title)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-usage",
    "issue-lifecycle#acceptance-lane-start-carried",
    "issue-lifecycle#acceptance-lane-start-room",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_refused(case: Case) -> None:
    case(refused)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-usage-off-ended",
    "issue-lifecycle#acceptance-lane-start-usage-off-no-time",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_refused_off_ended(case: Case) -> None:
    case(refused_off_ended)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-usage-off", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_started_off(case: Case) -> None:
    case(started_off)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-files",
    "issue-lifecycle#acceptance-lane-start-unread",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_files(case: Case) -> None:
    case(files)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-unread", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_filed_stopped(case: Case) -> None:
    case(filed_stopped)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-sub-issue",
    "issue-lifecycle#acceptance-lane-start-unread",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_sub_issue(case: Case) -> None:
    case(sub_issue)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-exists", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_exists(case: Case) -> None:
    case(exists)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-rerun",
    "issue-lifecycle#acceptance-lane-start-unread",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_rerun(case: Case) -> None:
    case(rerun)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-rerun",
    "issue-lifecycle#acceptance-lane-start-unread",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_unknown_send(case: Case) -> None:
    case(unknown_send)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-exists", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_stopped_spawn(case: Case) -> None:
    case(stopped_spawn)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-exists", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_stopped_refused(case: Case) -> None:
    case(stopped_refused)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-current-kit", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_behind_kit(case: Case) -> None:
    case(behind_kit)


@pytest.mark.criterion(
    "prototyping#acceptance-build-context", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_build_context(case: Case) -> None:
    case(build_context)


@pytest.mark.criterion(
    "prototyping#acceptance-build-context", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_build_context_none(case: Case) -> None:
    case(build_context_none)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-settings-file", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_settings_file(case: Case) -> None:
    case(settings_file)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-settings-logged", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_settings_logged(case: Case) -> None:
    case(settings_logged)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-settings-template", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_settings_template(case: Case) -> None:
    case(settings_template)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-settings-bad", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_settings_bad(case: Case) -> None:
    case(settings_bad)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-settings-head-start",
    source="tests/gate/kit/lane_start.py",
)
def test_lane_start_settings_head_start(case: Case) -> None:
    case(settings_head_start)


@pytest.mark.criterion(
    "issue-lifecycle#acceptance-lane-start-head-start", source="tests/gate/kit/lane_start.py"
)
def test_lane_start_head_start(case: Case) -> None:
    case(head_start)


def test_lane_start_help(case: Case) -> None:
    case(help_)
