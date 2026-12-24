"""Formulas the engine no longer uses, kept so recorded evidence stays
reproducible. Nothing under `src/` may import this.

`energy_score_until_m13` is `sensing.state.energy_score` as it stood from M2 to
2026-12-24, with the onset-activity term M13-04 dropped (FIELD-NOTES 2026-12-24;
docs/M13-04-DROP-PLAN.md). The M12-04 survey (2026-10-11), the M12-05 sessions
(2026-10-26, 2026-11-20) and the logged sessions before the change were all
measured with it, so the scripts that reproduce those numbers call this one.
"""

from __future__ import annotations


def energy_score_until_m13(
    loudness_dbfs: float,
    activity_density: float,
    speech_ratio: float,
    arousal: float | None,
) -> float:
    """0..1: loudness -60..-10 dBFS (0.30), onsets saturating at 4/s (0.20),
    speech (0.25), arousal (0.25, renormalised away when None)."""
    def c(x):
        return min(1.0, max(0.0, x))

    parts = [(0.30, c((loudness_dbfs + 60.0) / 50.0)), (0.20, c(activity_density / 4.0)),
             (0.25, c(speech_ratio))]
    if arousal is not None:
        parts.append((0.25, c((arousal + 1.0) / 2.0)))
    return sum(w * v for w, v in parts) / sum(w for w, _ in parts)
