"""v5.7 restart-faithfulness test: a restart must preserve BOTH arms verbatim.

Regression guard for the pre-v5.7 JSON restore path, which (a) culled the Live arm
to 180, (b) re-randomised non-colour genes, (c) injected trust bonds, and
(d) re-founded the Null control from scratch on every process restart.
"""

from __future__ import annotations

from backend.mirofish_lab.observer import MiroFishObservatory


def _fingerprint(sim):
    return sorted(
        (a.id, round(a.x, 4), round(a.y, 4), a.genome.body_color, repr(sorted(vars(a.genome).items())))
        for a in sim.living_agents
    )


def test_restart_restores_live_and_null_verbatim(tmp_path) -> None:
    obs = MiroFishObservatory(ledger_dir=tmp_path, seed=5003, founders_per_lineage=3, enable_metapopulation=False)
    for _ in range(40):
        obs.live.step_tick()
        obs.control.step_tick()
    live_fp = _fingerprint(obs.live)
    null_fp = _fingerprint(obs.control)
    tick = obs.live.world.tick_count
    obs.save_full_state()
    head_before = obs.last_hash
    obs.warehouse.close()

    obs2 = MiroFishObservatory(ledger_dir=tmp_path, seed=5003, founders_per_lineage=3, enable_metapopulation=False)
    import json as _json

    chain = [_json.loads(ln) for ln in (tmp_path / "event_chain.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    for prev, cur in zip(chain, chain[1:]):
        assert cur["prev_hash"] == prev["seq_hash"], "SHA-256 chain must continue across restarts"
    assert any(c["prev_hash"] == head_before for c in chain)
    assert obs2.live.world.tick_count == tick
    assert _fingerprint(obs2.live) == live_fp
    assert _fingerprint(obs2.control) == null_fp
    assert obs2.live.cortex is obs2.cortex
    assert obs2.control.cortex is None
    obs2.live.step_tick()
    obs2.control.step_tick()
    obs2.warehouse.close()
