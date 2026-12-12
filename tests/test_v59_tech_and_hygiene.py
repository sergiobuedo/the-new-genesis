"""v5.9 regression tests for full tech reachability, Ollama CPU timeout, and dead-agent pruning."""

from __future__ import annotations

from backend.mind.agent import OllamaCortex
from backend.mirofish_lab.observer import MiroFishObservatory
from backend.world.physics import CosmosWorld, WorldStructure


def test_full_tech_chain_bronze_glass_coil_edifice_reachable() -> None:
    w = CosmosWorld(seed=5901)
    # Place an active hearth near (10, 10)
    w.structures["H-1"] = WorldStructure(
        id="H-1",
        kind="hearth",
        sensory_name="crackling stone-ring hearth",
        creator_id="SYL-001",
        creator_lineage="Sylphid",
        created_day=1,
        x=10.0,
        y=10.0,
        fuel=80.0,
        tech_tier=1,
    )
    insights: dict[str, int] = {"build_lore": 2}

    # 1. Bronze metallurgy (requires 3 trials near hearth -> writes metallurgy_lore)
    crafted = None
    for _ in range(3):
        crafted, _, _, _ = w.attempt_empirical_experiment(
            "copper_ore", "tin_ore", ["copper_ore", "tin_ore"], insights, 10.0, 10.0, "SYL-001"
        )
    assert crafted == "bronze_tool"
    assert insights.get("metallurgy_lore", 0) >= 3

    # 2. Silica glass near hearth (2 trials)
    glass = None
    for _ in range(2):
        glass, _, _, _ = w.attempt_empirical_experiment(
            "shard_translucent", "clay_gray", ["shard_translucent", "clay_gray"], insights, 10.0, 10.0, "SYL-001"
        )
    assert glass == "silica_glass"

    # 3. Copper coil (electromagnetic induction) — previously unreachable due to ghost key 'bronze_lore'!
    coil = None
    for _ in range(2):
        coil, _, _, _ = w.attempt_empirical_experiment(
            "copper_ore", "magnetite_ore", ["copper_ore", "magnetite_ore"], insights, 10.0, 10.0, "SYL-001"
        )
    assert coil == "copper_coil"

    # 4. Multi-story architectural edifice (stone + silica_glass with build_lore >= 2)
    _, st, outcome, _ = w.attempt_empirical_experiment(
        "slab_dense", "silica_glass", ["slab_dense", "silica_glass"], insights, 10.0, 10.0, "SYL-001"
    )
    assert outcome == "breakthrough"
    assert st is not None and st.kind == "edifice"

    # 5. Refined fuel near hearth (previously shadowed by #9 crafted_ornament!) -> air_craft & orbital_satellite
    fuel = None
    for _ in range(2):
        fuel, _, _, _ = w.attempt_empirical_experiment(
            "resin_gold", "fossil_amber", ["resin_gold", "fossil_amber"], insights, 10.0, 10.0, "SYL-001"
        )
    assert fuel == "refined_fuel"
    _, st_comm, _, _ = w.attempt_empirical_experiment("copper_coil", "silica_glass", ["copper_coil", "silica_glass"], insights, 10.0, 10.0, "SYL-001")
    _, st_veh, _, _ = w.attempt_empirical_experiment("wheeled_cart", "refined_fuel", ["wheeled_cart", "refined_fuel"], insights, 10.0, 10.0, "SYL-001")
    _, st_air, _, _ = w.attempt_empirical_experiment("refined_fuel", "warm_cloak", ["refined_fuel", "warm_cloak"], insights, 10.0, 10.0, "SYL-001")
    _, st_sat, _, _ = w.attempt_empirical_experiment("copper_coil", "refined_fuel", ["copper_coil", "refined_fuel"], insights, 10.0, 10.0, "SYL-001")
    assert st_comm is not None and st_comm.kind == "comm_relay"
    assert st_veh is not None and st_veh.kind == "land_vehicle"
    assert st_air is not None and st_air.kind == "air_craft"
    assert st_sat is not None and st_sat.kind == "orbital_satellite"


def test_ollama_timeout_allows_cpu_inference() -> None:
    c = OllamaCortex()
    assert c._client.timeout.read is None or c._client.timeout.read >= 30.0


def test_prune_dead_agents_and_persist_cortex_calls(tmp_path) -> None:
    obs = MiroFishObservatory(ledger_dir=tmp_path, seed=5902, founders_per_lineage=3, enable_metapopulation=False)
    all_ids = list(obs.live.agents.keys())
    # Mark first two agents dead; reference the first one as parent of the third (living) agent
    obs.live.agents[all_ids[0]].alive = False
    obs.live.agents[all_ids[1]].alive = False
    obs.live.agents[all_ids[2]].parents = (all_ids[0], "")

    pruned = obs.live.prune_dead_agents()
    assert pruned == 1
    assert all_ids[0] in obs.live.agents  # referenced deceased parent kept
    assert all_ids[1] not in obs.live.agents  # unreferenced deceased agent pruned

    obs.cortex.total_calls = 42
    obs.save_full_state()
    obs.warehouse.close()

    obs2 = MiroFishObservatory(ledger_dir=tmp_path, seed=5902, founders_per_lineage=3, enable_metapopulation=False)
    assert obs2.cortex.total_calls == 42
    obs2.warehouse.close()


def test_cortex_queue_backpressure_and_dead_skip(tmp_path) -> None:
    import asyncio

    obs = MiroFishObservatory(ledger_dir=tmp_path, seed=5903, founders_per_lineage=2, enable_metapopulation=False)
    ag = obs.live.living_agents[0]
    ag.alive = False
    ag.pending_cortex = True

    called = False

    async def _fake_deliberate(*args, **kwargs):
        nonlocal called
        called = True
        return {"thought": "x", "intent": "forage", "utterance": "ba", "referent": "food", "wonder": False}

    obs.cortex.deliberate = _fake_deliberate  # type: ignore[method-assign]
    asyncio.run(obs._run_cortex_for_agent(ag, "prompt"))
    assert called is False
    assert ag.pending_cortex is False
    obs.warehouse.close()


def test_scientific_health_report_detects_invariants(tmp_path) -> None:
    obs = MiroFishObservatory(ledger_dir=tmp_path, seed=5904, founders_per_lineage=2, enable_metapopulation=False)
    obs.cortex.available = True
    obs.cortex.total_calls = 25
    # With >= 20 calls and zero living non-default thoughts, watchdog must flag it!
    rep_bad = obs.scientific_health_report()
    assert rep_bad["ok"] is False
    assert "zero_living_llm_thoughts" in rep_bad["warnings"]

    # Once a living agent has a real LLM thought, watchdog clears!
    obs.live.living_agents[0].inner_thought = "I smell rain coming over the ridge."
    rep_ok = obs.scientific_health_report()
    assert rep_ok["ok"] is True
    assert rep_ok["living_llm_thoughts"] == 1
    assert rep_ok["warnings"] == []
    obs.warehouse.close()
