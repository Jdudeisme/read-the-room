"""Pure helpers and the stop rule of scripts/m13_alone_or_not.py (M13-02)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

_PATH = Path(__file__).resolve().parents[1] / "scripts" / "m13_alone_or_not.py"
_spec = importlib.util.spec_from_file_location("m13_alone_or_not", _PATH)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


def test_the_upper_quartile_sees_a_second_voice_the_median_misses():
    """Two perfectly distinct voices, one doing 20 % of the talking: 32 % of
    the pairs are cross-voice, so only the upper quartile moves."""
    talk = np.eye(2)[[0] * 16 + [1] * 4]
    assert m.pair_quantiles(talk) == (0.0, 1.0)
    assert m.pair_quantiles(np.eye(2)[[0] * 20]) == (0.0, 0.0)


def test_stage1_puts_the_cut_halfway_between_the_nearest_takes():
    r = m.stage1({"a": 0.5, "b": 0.7}, {"c": 0.9, "d": 0.8})
    assert r["go"] and r["cut"] == pytest.approx(0.75)
    assert (r["highest_alone"][0], r["lowest_not_alone"][0]) == ("b", "d")


@pytest.mark.parametrize("alone", [0.8, 0.85])
def test_stage1_stops_on_a_tie_or_an_overlap(alone):
    r = m.stage1({"a": 0.5, "b": alone}, {"c": 0.8})
    assert not r["go"] and r["cut"] is None


def test_the_take_lists_are_the_plans():
    assert len(m.ALONE) == 16 + 18 and len(m.NOT_ALONE) == 2 + 9
    assert not {t for t in m.NOT_ALONE if t.endswith(("-I32", "-I76"))}  # gated
