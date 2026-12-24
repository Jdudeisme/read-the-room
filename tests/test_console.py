"""Console renderer: the headcount line (M13-01)."""

from __future__ import annotations

import io

import pytest
from conftest import make_state

from sensing.consumers.console import ConsoleRenderer
from sensing.state import HeadcountBucket


@pytest.mark.parametrize("basis, unclear", [("fallback", True), ("counted", False), (None, False)])
def test_headcount_line_says_when_the_count_is_unclear(basis, unclear):
    out = io.StringIO()
    ConsoleRenderer(stream=out).on_state(
        make_state(headcount_bucket=HeadcountBucket.SOLO, headcount_basis=basis))
    line = next(ln for ln in out.getvalue().splitlines() if "headcount" in ln)
    assert "solo" in line
    assert ("count unclear" in line) is unclear
