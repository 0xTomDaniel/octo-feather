"""The pytest item of tests/gate/kit/index_links.py's scenario (what it proves: its docstring), run
as that file's command through `case` (tests/gate/kit/conftest.py)."""

from collections.abc import Callable

import pytest
from index_links import index_links

Case = Callable[..., None]


@pytest.mark.e2e
@pytest.mark.criterion("index#acceptance-index-links", source="tests/gate/kit/index_links.py")
def test_index_links(case: Case) -> None:
    case(index_links)
