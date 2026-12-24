"""Pure helpers and the two rules of scripts/m13_alone_or_not.py (M13-02)."""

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


# -- stage 2 --------------------------------------------------------------------


def _night(guests=4, **over):
    """A perfect night, two guests at a time; `over` maps an id to its value."""
    takes = []
    for a in range(1, guests + 1, 2):
        v, w = f"V{a}", f"V{a + 1}"
        whos = [([x], h) for x in (v, w) for h in ("nat", "ani", "H")]
        whos += [(p, h) for p in (["F", v], ["F", w], [v, w]) for h in ("nat", "H")]
        for who, how in whos:
            tid = "_".join([*who, how])
            alone = len(who) == 1
            takes.append({"id": tid, "who": who, "how": how, "upper": over.get(tid, 0.7 if alone else 0.95),
                          "shipped": {"solo": 90, "pair": 5}})  # today's headcount misses every pair
    return takes


@pytest.mark.parametrize("over, outcome", [
    ({}, "PASS"),
    ({"F_V1_nat": 0.8, "F_V1_H": 0.8}, "PASS"),  # one missed pair on each side is allowed
    ({"F_V1_H": 0.8, "V1_V2_H": 0.8}, "FILED"),
    ({"V3_H": 0.9}, "FILED"),  # nobody alone may read as two
    ({"V3_ani": m.CUT}, "DROPPED"),  # on the cut is "not alone"
    ({"F_V1_nat": 0.8, "F_V2_nat": 0.8}, "DROPPED"),
])
def test_stage2_outcomes(over, outcome):
    assert m.stage2(_night(**over))["outcome"].startswith(outcome)


def test_stage2_must_beat_todays_headcount():
    takes = _night()
    for t in takes:  # today's headcount gets everything right
        t["shipped"] = {"solo": 90} if len(t["who"]) == 1 else {"pair": 90}
    assert m.stage2(takes)["outcome"] == "DROPPED"


def test_stage2_gives_no_verdict_on_too_few_guests():
    assert m.stage2(_night(guests=2))["outcome"].startswith("INCOMPLETE")
    short = [t for t in _night() if t["id"] != "V4_ani"]
    assert m.stage2(short)["outcome"] == "INCOMPLETE: 3 of 4 guests"


def test_stage2_takes_one_guest_visits_but_not_only_those():
    guest_pairs = lambda t: len(t["who"]) == 2 and "F" not in t["who"]  # noqa: E731
    one_guest_only = [t for t in _night() if not guest_pairs(t)]
    assert m.stage2(one_guest_only)["outcome"].startswith("INCOMPLETE: no pair of two guests")
    mixed = one_guest_only + [t for t in _night() if t["who"] == ["V1", "V2"]]
    assert m.stage2(mixed)["outcome"].startswith("PASS")


@pytest.mark.parametrize("take, ok", [
    ("m13s-20261230-V1-nat", True), ("m13s-20261230-F+V2-H", True), ("m13s-20261230-V1+V2-natb", True),
    ("m13s-20261230-F-nat", False), ("m13s-20261230-V1-loud", False), ("m12s-20261120-S-C1", False),
])
def test_stage2_take_names(take, ok):
    assert bool(m.STAGE2_ID.match(take)) is ok
