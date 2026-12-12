"""Verification tests for v5.0-protocol organic scalability (1:1 72 -> 1,000 citizens).

Verifies:
1. Exact mathematical equivalence of SpatialHashGrid vs brute-force O(N^2) radius scans.
2. Strict symmetry of compute_adaptive_focal_cap() between Live and Null arms (zero Deus Ex Machina).
3. Organic focal capacity growth from 72 (foraging band) up to 1,000 (city) driven solely by real achievements.
4. Emergent footpath tracking and snapshot_for_ui() export.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from backend.mirofish_lab.observer import MiroFishObservatory, PopulationSimulation
from backend.world.physics import WorldStructure
from backend.world.spatial_grid import SpatialHashGrid


@dataclass
class _Point:
    id: int
    x: float
    y: float


def test_spatial_hash_grid_exact_equivalence() -> None:
    rng = random.Random(4202)
    pts = [_Point(i, rng.uniform(-120.0, 120.0), rng.uniform(-120.0, 120.0)) for i in range(500)]
    grid: SpatialHashGrid[_Point] = SpatialHashGrid(cell_size=8.0)
    grid.rebuild(pts)

    for radius in (3.5, 5.5, 7.0, 15.0):
        for q in pts[:40]:
            expected = {
                p.id
                for p in pts
                if p is not q and math.hypot(p.x - q.x, p.y - q.y) <= radius
            }
            got = {p.id for p in grid.query_radius(q.x, q.y, radius, exclude=q)}
            assert got == expected, f"Mismatch at r={radius} for point {q.id}"


def test_adaptive_focal_cap_symmetric_and_organic() -> None:
    live = PopulationSimulation(seed=5001, founders_per_lineage=3, enable_culture=True, allow_refugia=False)
    null = PopulationSimulation(seed=5001, founders_per_lineage=3, enable_culture=False, allow_refugia=False)

    # Identical initial state -> identical base cap of 72 (zero bias toward Live)
    assert live.compute_adaptive_focal_cap() == 72
    assert null.compute_adaptive_focal_cap() == 72

    # If a society organically develops crops, domestication, structures, and discoveries, capacity rises smoothly
    live.crops_planted = 60
    live.domesticated_count = 10
    for i in range(15):
        live.world.structures[f"st_{i}"] = WorldStructure(
            id=f"st_{i}",
            kind="shelter",
            sensory_name="stone-timber shelter",
            creator_id="SYL-001",
            creator_lineage="Sylphid",
            created_day=10,
            x=float(i),
            y=float(i),
        )
    for j in range(15):
        live.discoveries[f"disc_{j}"] = j + 1

    # 72 + 90 + 40 + 120 + 90 = 412 (town scale)
    assert live.compute_adaptive_focal_cap() == 412
    assert null.compute_adaptive_focal_cap() == 72

    # Hard upper bound is 1,000 real 1:1 citizens
    live.crops_planted = 500
    live.domesticated_count = 100
    for i in range(15, 100):
        live.world.structures[f"st_{i}"] = WorldStructure(
            id=f"st_{i}",
            kind="edifice",
            sensory_name="multi-story edifice",
            creator_id="SYL-001",
            creator_lineage="Sylphid",
            created_day=50,
            x=float(i),
            y=0.0,
        )
    for j in range(15, 80):
        live.discoveries[f"disc_{j}"] = j + 1
    assert live.compute_adaptive_focal_cap() == 1000


def test_footpaths_and_focal_cap_exported_in_snapshot(tmp_path) -> None:
    obs = MiroFishObservatory(
        ledger_dir=tmp_path,
        seed=5002,
        founders_per_lineage=3,
        enable_metapopulation=False,
    )
    # Run 25 ticks so footpaths are sampled (every 10 ticks) and reach weight >= 2.0
    for _ in range(25):
        obs.live.step_tick()
    snap = obs.snapshot_for_ui()
    assert "footpaths" in snap
    assert isinstance(snap["footpaths"], list)
    assert "focal_cap" in snap["metrics"]
    assert "control_focal_cap" in snap["metrics"]
    assert snap["metrics"]["focal_cap"] >= 72
    assert snap["metrics"]["control_focal_cap"] == 72

    # Verify fast WebSocket snapshot works cleanly (including for pregnant agents)
    first_agent = obs.live.living_agents[0]
    first_agent.is_pregnant = True
    first_agent.gestation_ticks = 1620
    fast_snap = obs.snapshot_fast_for_ui()
    assert fast_snap["fast"] is True
    assert len(fast_snap["agents"]) == len(obs.live.living_agents)
    assert any(a["gestation_pct"] == 25 for a in fast_snap["agents"])


def test_cairns_do_not_evict_hearths_or_shelters() -> None:
    from backend.world.physics import CosmosWorld

    w = CosmosWorld(seed=5004)
    for i in range(60):
        w.structures[f"cairn_{i}"] = WorldStructure(
            id=f"cairn_{i}",
            kind="cairn",
            sensory_name="burial cairn",
            creator_id="SYL-001",
            creator_lineage="Sylphid",
            created_day=i,
            x=float(i),
            y=0.0,
            tech_tier=1,
        )
    w.structures["hearth_1"] = WorldStructure(
        id="hearth_1",
        kind="hearth",
        sensory_name="crackling stone-ring hearth",
        creator_id="SYL-001",
        creator_lineage="Sylphid",
        created_day=61,
        x=5.0,
        y=5.0,
        fuel=40.0,
        tech_tier=1,
    )
    w.structures["shelter_1"] = WorldStructure(
        id="shelter_1",
        kind="shelter",
        sensory_name="stone-timber shelter",
        creator_id="SYL-001",
        creator_lineage="Sylphid",
        created_day=61,
        x=6.0,
        y=6.0,
        tech_tier=1,
    )
    w.step_environment()
    assert "hearth_1" in w.structures
    assert "shelter_1" in w.structures
    assert sum(1 for s in w.structures.values() if s.kind == "cairn") <= 45
