"""Pure helpers and the decision of scripts/m13_activity_compare.py (M13-04)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from sensing.state import energy_score

_PATH = Path(__file__).resolve().parents[1] / "scripts" / "m13_activity_compare.py"
_spec = importlib.util.spec_from_file_location("m13_activity_compare", _PATH)
m13 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m13)  # also puts scripts/ on the path
from frozen_scores import energy_score_until_m13  # noqa: E402

SR = 16_000


@pytest.mark.parametrize("arousal", [None, -0.4, 0.7])
def test_energy_matches_the_score_before_and_after_the_term_was_dropped(arousal):
    before = energy_score_until_m13(-32.0, 1.7, 0.6, arousal)
    assert m13.energy(-32.0, 1.7 / 4, 0.6, arousal) == pytest.approx(before)
    assert m13.energy(-32.0, None, 0.6, arousal) == pytest.approx(energy_score(-32.0, 0.6, arousal))


def test_the_frozen_score_keeps_its_recorded_values():
    """Values of the four-term `energy_score` as it stood at 2667b60."""
    assert energy_score_until_m13(-35.0, 2.0, 0.5, None) == pytest.approx(0.5)
    assert energy_score_until_m13(-10.0, 4.0, 0.0, -1.0) == pytest.approx(0.5)
    assert energy_score_until_m13(-60.0, 8.0, 0.0, -1.0) == pytest.approx(0.2)  # saturates at 4/s


def test_dropping_the_term_renormalises_the_rest():
    assert m13.energy(-10.0, None, 1.0, 1.0) == pytest.approx(1.0)
    assert m13.energy(-60.0, None, 1.0, -1.0) == pytest.approx(0.25 / 0.80)


def test_replacements_ignore_loudness_and_count_bursts():
    rng = np.random.default_rng(1)
    noise = 0.01 * rng.standard_normal(5 * SR)
    bursts = noise.copy()
    for s in range(1, 5):  # four 100 ms bursts, 20 dB up
        bursts[s * SR:s * SR + 1600] *= 10
    _, still, none = m13.raw_terms(noise)
    _, moving, four = m13.raw_terms(bursts)
    assert none == 0.0 and four == pytest.approx(4 / 5)
    assert moving > still
    assert m13.raw_terms(8 * bursts)[1:] == pytest.approx((moving, four), rel=1e-3)


def test_separation():
    assert m13.separation(np.array([1.0, 2.0]), np.array([3.0, 4.0])) == 1.0
    assert m13.separation(np.array([1.0, 2.0]), np.array([1.0, 2.0])) == 0.5


def test_interval_sees_a_real_gain_and_not_a_tie():
    rng = np.random.default_rng(2)
    base = [rng.standard_normal(90) for _ in range(3)]
    calm = [{"a": b, "b": b, "c": b} for b in base[:2]]
    lively = [{"a": base[2] + 2, "b": base[2], "c": base[2]}]
    diff, low, _ = m13.difference_interval(calm, lively, "a", "b", reps=200)
    assert diff > 0.2 and low > 0
    assert m13.difference_interval(calm, lively, "b", "c", reps=50) == (0.0, 0.0, 0.0)


UP, FLAT, DOWN = (0.1, 0.05, 0.2), (0.0, -0.1, 0.1), (-0.1, -0.2, -0.05)


def _cond(gain=UP, **no):
    return {1: no.get("c1", True), 2: no.get("c2", True), 3: {"d1": gain, "d2": gain}, 4: no.get("c4", True)}


@pytest.mark.parametrize("movement, fixed, dropped, drop_ok, outcome", [
    (_cond(), _cond(FLAT), FLAT, True, "movement"),
    (_cond(), _cond((0.3, 0.2, 0.4)), FLAT, True, "fixed"),  # both pass: larger gain
    (_cond(c1=False), _cond(c2=False), FLAT, True, "drop"),
    (_cond(c4=False), _cond(FLAT), FLAT, False, "shipped"),  # dropping does harm
    (_cond(FLAT), _cond(FLAT), DOWN, True, "shipped"),  # shown to separate worse
])
def test_decision(movement, fixed, dropped, drop_ok, outcome):
    got = m13.decide({"movement": movement, "fixed": fixed}, {"d1": dropped, "d2": FLAT}, drop_ok)
    assert got == outcome
