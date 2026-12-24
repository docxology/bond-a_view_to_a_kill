"""Tests for the ZORIN mission provider adapter (mission.py) + BOND-API wiring."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest
from bond_api.protocol import (
    MissionPlan,
    MissionProvider as ProtocolMissionProvider,
    ReconRequest,
    Step,
    run_mission,
)

from a_view_to_a_kill import chip_supply_chain as chip
from a_view_to_a_kill import mine_flood as flood
from a_view_to_a_kill import race_analytics as race
from a_view_to_a_kill.mission import (
    ACQUIRED_FIRMS,
    COVER_BOOST,
    MissionProvider,
    PACKAGE_VERSION,
    SEED,
    gadget_registry,
)


def test_provider_satisfies_protocol() -> None:
    provider = MissionProvider()
    assert isinstance(provider, ProtocolMissionProvider)
    assert provider.film == "a_view_to_a_kill"


def test_brief_declares_zorin_mission() -> None:
    brief = MissionProvider().brief()
    assert brief.codename == "ZORIN"
    assert brief.film == "a_view_to_a_kill"
    # one objective per model, one asset per fixed dataset
    assert len(brief.objectives) == 6
    assert len(brief.assets) == 3
    assert any(c.kind == "determinism" for c in brief.constraints)


def test_brief_assets_are_measured_not_hardcoded() -> None:
    """Asset payloads must track the pure core, so they cannot go stale."""
    brief = MissionProvider().brief()
    assets = {a.name: a.payload for a in brief.assets}
    chain = chip.build_default_supply_chain()
    mine = flood.build_default_mine()
    assert assets["supply_chain"] == {"nodes": len(chain.suppliers), "links": len(chain.links)}
    assert assets["main_strike"] == {"chambers": len(mine.chambers), "tunnels": len(mine.tunnels)}
    assert assets["race_card"] == {
        "horses": len(race.form_ratings(race.FORM_TABLE)),
        "records": len(race.FORM_TABLE),
    }


def test_recon_findings_quote_measured_dataset_sizes() -> None:
    """Every count in a recon finding must equal the live computed value."""
    report = MissionProvider().recon(ReconRequest("survey"))
    findings = {f.label: f.detail for f in report.findings}
    chain = chip.build_default_supply_chain()
    mine = flood.build_default_mine()
    assert f"{len(chain.suppliers)} firms" in findings["supply_chain"]
    assert f"{len(chain.links)} supply links" in findings["supply_chain"]
    assert f"{len(mine.chambers)} chambers" in findings["mine"]
    assert f"{len(mine.tunnels)} tunnels" in findings["mine"]
    assert f"{sum(c.volume for c in mine.chambers):.0f} m^3" in findings["mine"]
    assert f"{len(race.FORM_TABLE)} records" in findings["race_card"]
    assert findings["goal"] == "survey"


def test_full_mission_flow_is_deterministic() -> None:
    provider = MissionProvider()
    a = run_mission(provider, ReconRequest("run"))
    b = run_mission(provider, ReconRequest("run"))
    assert json.dumps(a.outcome.results, sort_keys=True) == json.dumps(b.outcome.results, sort_keys=True)
    assert a.outcome.success is True
    assert a.outcome.provenance.seed == SEED
    assert a.outcome.provenance.package_version == PACKAGE_VERSION
    assert a.outcome.provenance.wall_time_s == 0.0
    assert len(a.outcome.provenance.input_hash) == 64


def test_execute_reports_all_concept_groups() -> None:
    provider = MissionProvider()
    outcome = provider.execute(provider.plan(provider.brief()))
    assert set(outcome.results) >= {
        "chip",
        "flood",
        "race",
        "acquisition",
        "valley",
        "market",
        "steps_completed",
    }
    assert "top_choke_points" in outcome.results["chip"]
    assert "flooded_fraction" in outcome.results["flood"]
    assert "detection_risk" in outcome.results["race"]
    assert "optimal_hhi" in outcome.results["acquisition"]
    assert "capacity_loss" in outcome.results["valley"]
    assert "kelly_stake" in outcome.results["market"]


def test_debrief_has_lessons() -> None:
    provider = MissionProvider()
    debrief = run_mission(provider, ReconRequest("run"))
    assert len(debrief.lessons) >= 1


def test_mission_metrics_match_pure_core_directly() -> None:
    """The mission-reported metrics must equal the pure-core computations."""
    provider = MissionProvider()
    outcome = provider.execute(provider.plan(provider.brief()))
    chain = chip.build_default_supply_chain()
    assert outcome.results["chip"]["hhi_before"] == pytest.approx(chip.hhi(chain))
    assert outcome.results["chip"]["hhi_after"] == pytest.approx(chip.post_elimination_hhi(chain, ACQUIRED_FIRMS))
    sim = flood.simulate_flood(flood.build_default_mine(), ("adit",), flood.FloodParams(10.0, 900.0))
    assert outcome.results["flood"]["flooded_fraction"] == pytest.approx(flood.flooded_fraction(sim, 900.0))
    ratings = race.form_ratings(race.FORM_TABLE)
    monkey = {name: hr.rating for name, hr in ratings.items()}
    cover = race.cover_viability(monkey, race.FORM_TABLE, "Pegasus", COVER_BOOST, 0.5)
    assert outcome.results["race"]["expected_value"] == pytest.approx(cover["expected_value"])


def test_gadgets_registered_and_callable() -> None:
    assert "a_view_to_a_kill" in gadget_registry
    assert gadget_registry.gadgets_for("a_view_to_a_kill") == (
        "chip_metrics",
        "flood_metrics",
        "race_metrics",
        "acquisition_metrics",
        "valley_metrics",
        "market_metrics",
    )
    assert "hhi_before" in gadget_registry.lookup("a_view_to_a_kill", "chip_metrics")()
    assert "water_balance_error" in gadget_registry.lookup("a_view_to_a_kill", "flood_metrics")()
    assert "detection_risk" in gadget_registry.lookup("a_view_to_a_kill", "race_metrics")()
    assert "optimal_hhi" in gadget_registry.lookup("a_view_to_a_kill", "acquisition_metrics")()
    assert "capacity_loss" in gadget_registry.lookup("a_view_to_a_kill", "valley_metrics")()
    assert "kelly_stake" in gadget_registry.lookup("a_view_to_a_kill", "market_metrics")()


def test_gadgets_are_deterministic() -> None:
    lookup = gadget_registry.lookup
    a = json.dumps(lookup("a_view_to_a_kill", "chip_metrics")(), sort_keys=True)
    b = json.dumps(lookup("a_view_to_a_kill", "chip_metrics")(), sort_keys=True)
    assert a == b


def test_flood_water_balance_is_machine_precise_in_mission() -> None:
    provider = MissionProvider()
    outcome = provider.execute(provider.plan(provider.brief()))
    assert outcome.results["flood"]["water_balance_error"] < 1e-9


def _plan_with_params(provider: MissionProvider, step_name: str, **params: object) -> MissionPlan:
    steps = []
    for step in provider.plan(provider.brief()).steps:
        if step.name == step_name:
            step = replace(step, params={**step.params, **params})
        steps.append(step)
    return MissionPlan(steps=tuple(steps))


def test_execute_consumes_plan_acquisition_budget() -> None:
    provider = MissionProvider()
    default = provider.execute(provider.plan(provider.brief()))
    alternate = provider.execute(_plan_with_params(provider, "acquisition", budget=1))
    assert alternate.results["acquisition"]["budget"] == 1
    assert alternate.results["acquisition"]["optimal_hhi"] != default.results["acquisition"]["optimal_hhi"]
    assert alternate.provenance.input_hash != default.provenance.input_hash


def test_execute_consumes_plan_acquire_and_boost() -> None:
    provider = MissionProvider()
    default = provider.execute(provider.plan(provider.brief()))
    acquired = provider.execute(_plan_with_params(provider, "supply_chain", acquire=["intel_fab"]))
    assert acquired.results["chip"]["scenario_acquired"] == ["intel_fab"]
    assert acquired.results["chip"]["hhi_after"] != default.results["chip"]["hhi_after"]

    boosted = provider.execute(_plan_with_params(provider, "race_cover", boost=0.9))
    assert boosted.results["race"]["pegasus_win_delta"] != default.results["race"]["pegasus_win_delta"]


def test_execute_provenance_is_stable_for_a_fixed_plan() -> None:
    provider = MissionProvider()
    plan = provider.plan(provider.brief())
    first = provider.execute(plan)
    second = provider.execute(plan)
    assert first.provenance.input_hash == second.provenance.input_hash
    assert json.dumps(first.results, sort_keys=True) == json.dumps(second.results, sort_keys=True)


def test_execute_accepts_a_partial_plan() -> None:
    provider = MissionProvider()
    steps = tuple(
        Step(name=name, action="noop", params={})
        for name in ("supply_chain", "acquisition", "mine_flood", "valley", "race_cover", "market")
    )
    outcome = provider.execute(MissionPlan(steps=steps))
    assert outcome.success is True
    assert outcome.results["acquisition"]["budget"] == 2


def test_execute_rejects_unsupported_ingress() -> None:
    provider = MissionProvider()
    plan = _plan_with_params(provider, "mine_flood", ingress="shaft_a")
    with pytest.raises(ValueError, match="ingress must be 'adit'"):
        provider.execute(plan)


def test_execute_rejects_scalar_acquisition_set() -> None:
    provider = MissionProvider()
    plan = _plan_with_params(provider, "supply_chain", acquire="intel_fab")
    with pytest.raises(ValueError, match="must be a list"):
        provider.execute(plan)
