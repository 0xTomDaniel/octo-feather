"""The pytest items of tests/gate/kit/inbox_notice.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py), tagged
with the criterion it proves, its source that file (quality #qc-capture)."""

from collections.abc import Callable

import pytest
from inbox_notice import digest_listed, notice_dismissed, notice_listed

Case = Callable[..., None]
SOURCE = "tests/gate/kit/inbox_notice.py"


@pytest.mark.criterion("inbox#acceptance-notice-listed", source=SOURCE)
def test_digest_listed(case: Case) -> None:
    case(digest_listed)


def test_notice_listed(case: Case) -> None:
    case(notice_listed)


@pytest.mark.criterion("inbox#acceptance-notice-dismissed", source=SOURCE)
def test_notice_dismissed(case: Case) -> None:
    case(notice_dismissed)
