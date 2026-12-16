"""The pytest items of tests/gate/kit/verify_launch_fails.py's scenarios (what they prove: its
docstring), each run as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from verify_launch_fails import verify_app, verify_octo_feather

Case = Callable[..., None]
SOURCE = "tests/gate/kit/verify_launch_fails.py"


@pytest.mark.criterion("quality#acceptance-verify-launch-fails", source=SOURCE)
@pytest.mark.parametrize("lang", ["python", "typescript"])
def test_verify_app(case: Case, lang: str) -> None:
    case(verify_app, lang)


@pytest.mark.criterion("quality#acceptance-verify-launch-fails", source=SOURCE)
def test_verify_octo_feather(case: Case) -> None:
    case(verify_octo_feather)
