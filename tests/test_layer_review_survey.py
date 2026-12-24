"""Pure helpers of scripts/layer_review_survey.py (no models, no audio files)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from sensing.headcount import HeadcountEstimator

_PATH = Path(__file__).resolve().parents[1] / "scripts" / "layer_review_survey.py"
_spec = importlib.util.spec_from_file_location("layer_review_survey", _PATH)
survey = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(survey)


def test_fallback_is_what_the_estimator_returns_when_no_cluster_passes():
    # 12 equally sized, mutually distant "voices": each holds 1/12 < 10 % of
    # the evidence, so none passes the floor. Quiet, so the crowd path stays
    # out of it. This is the case FIELD-NOTES 2026-12-24 finding 1 is about.
    est = HeadcountEstimator()
    voices = np.repeat(np.eye(12, dtype=np.float32), 3, axis=0)
    est.add(voices, [1.25] * 36, now=1.0)
    r = est.estimate(speech_ratio=0.5, loudness_dbfs=-50.0)
    frame = {"headcount_raw_clusters": r.raw_clusters, "headcount_fragmentation": r.fragmentation}
    assert r.log2_count == 0.0  # published as solo
    assert survey.is_fallback(frame)


@pytest.mark.parametrize("raw, frag", [(1, 0.2), (2, 1.0), (None, None)])
def test_counted_or_absent_readings_are_not_fallback(raw, frag):
    assert not survey.is_fallback({"headcount_raw_clusters": raw, "headcount_fragmentation": frag})


def test_median_pair_distance_ignores_self_pairs():
    assert survey.median_pair_distance(np.eye(4)) == pytest.approx(1.0)
    assert survey.median_pair_distance(np.ones((3, 1))) == pytest.approx(0.0)


def test_mostly_new_and_distinct_seconds():
    spans = [(0.0, 1.25), (0.625, 1.875), (4.0, 5.0)]
    assert survey.distinct_seconds(spans) == pytest.approx(2.875)
    assert survey.mostly_new(spans, 1.25, 0.625) == [1, 2]


def test_unique_frames_drops_replayed_history(tmp_path):
    f = tmp_path / "x.frames.jsonl"
    rows = [{"timestamp": 2, "loudness_dbfs": -1}, {"timestamp": 1, "loudness_dbfs": -2},
            {"timestamp": 2, "loudness_dbfs": -1}, {"type": "recommendation", "timestamp": 3}]
    f.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    assert [d["timestamp"] for d in survey.unique_frames(f)] == [1, 2]
