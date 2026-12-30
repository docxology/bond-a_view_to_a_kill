"""Tests for ZORIN manuscript variable hydration (manuscript_variables.py)."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

import pytest
import yaml

from a_view_to_a_kill import __version__
from a_view_to_a_kill import manuscript_variables as msv
from a_view_to_a_kill import metrics
from a_view_to_a_kill import mission
from a_view_to_a_kill import race_analytics as race
from a_view_to_a_kill.figures import render_mission_figures

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = PACKAGE_ROOT / "docs" / "manuscript"

_TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def test_load_manuscript_config_loads_yaml() -> None:
    config = msv.load_manuscript_config()
    assert config["paper"]["title"].startswith("A View to a Kill")
    assert "keywords" in config


def test_load_manuscript_config_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        msv.load_manuscript_config(MANUSCRIPT / "does_not_exist.yaml")


def test_load_manuscript_config_non_mapping_raises(tmp_path: Path) -> None:
    bogus = tmp_path / "config.yaml"
    bogus.write_text("just a string\n", encoding="utf-8")
    with pytest.raises(ValueError):
        msv.load_manuscript_config(bogus)


def test_scenario_from_config_file_matches_default_scenario() -> None:
    assert msv.scenario_from_config_file() == metrics.DEFAULT_SCENARIO


def test_scenario_from_config_file_rejects_non_mapping_experiment(tmp_path: Path) -> None:
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    config["experiment"] = "not-a-mapping"
    bogus = tmp_path / "config.yaml"
    bogus.write_text(yaml.safe_dump(config), encoding="utf-8")
    with pytest.raises(ValueError, match="experiment"):
        msv.scenario_from_config_file(bogus)


def test_generate_variables_returns_expected_tokens(tmp_path: Path) -> None:
    variables = msv.generate_variables(require_outputs=True)
    root = Path(__file__).resolve().parents[1]
    record = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    config = yaml.safe_load((root / "docs/manuscript/config.yaml").read_text())
    version = record["version"]
    assert version == __version__ == config["paper"]["version"] == "2026.12.30"
    assert config["publication"]["release_status"] == "unreleased"
    assert config["publication"]["intended_version"] == version
    assert config["paper"]["date"] == "2026-08-04"
    citation = yaml.safe_load((root / "CITATION.cff").read_text())
    assert citation["version"] == version
    assert "date-released" not in citation
    for filename in ("codemeta.json", ".zenodo.json"):
        assert json.loads((root / filename).read_text())["version"] == version
    assert json.loads((root / ".zenodo.json").read_text())["access_right"] == "open"
    assert f"## [{version}] (planned)" in (root / "CHANGELOG.md").read_text()
    assert version == variables["ZORIN_VERSION"] == metrics.PACKAGE_VERSION == mission.PACKAGE_VERSION

    def load_metadata(name: str) -> dict:
        return yaml.safe_load((root / name).read_text())

    plan = load_metadata("experiment_plan.yaml")
    original = load_metadata("data/experiment_plan.yaml")
    profile = load_metadata("domain_profile.yaml")
    scenarios = original["conditions"]
    assert [row["name"] for row in plan["conditions"]] == list(scenarios)
    assert [row["description"] for row in plan["conditions"]] == [row["primary_metric"] for row in scenarios.values()]
    assert plan["ablations"] == [row["ablation"] for row in scenarios.values()]
    assert plan["baselines"] == [original["baseline"]]
    assert {tag.removeprefix("fig:") for tag in plan["expected_figures"]} == {
        Path(name).stem for name in original["expected_figures"]
    }
    assert profile["artifact_expectations"] == load_metadata("data/domain_profile.yaml")["artifact_expectations"]
    assert profile["benchmark_rubric"]["coverage_fail_under"] == 90
    for key in (
        "ZORIN_TITLE",
        "ZORIN_CODENAME",
        "ZORIN_FILM",
        "SC_NODES",
        "SC_HHI_BEFORE",
        "FLOOD_FRACTION",
        "RACE_TOP_HORSE",
        "COVER_DETECTION_RISK",
        "ACQ_OPTIMAL_HHI",
        "VALLEY_LOSS",
        "MARKET_KELLY",
        "PYTHON_VERSION",
        "MANUSCRIPT_DATE",
    ):
        assert key in variables
        assert variables[key] != ""
    assert variables["ZORIN_CODENAME"] == "ZORIN"

    config = msv.load_manuscript_config()
    assert variables["CONFIG_FIRST_AUTHOR"] == config["authors"][0]["name"]
    alternate = tmp_path / "config.yaml"
    payload = metrics.run_mission_metrics(metrics.DEFAULT_SCENARIO)

    def author_token() -> str:
        alternate.write_text(yaml.safe_dump(config), encoding="utf-8")
        return msv.generate_variables(config_path=alternate, metrics=payload)["CONFIG_FIRST_AUTHOR"]

    config["authors"] = [{"name": "First Writer"}, {"name": "Second Writer"}]
    assert author_token() == "First Writer"
    del config["authors"]
    assert author_token() == ""
    for authors in ([], [{}]):
        config["authors"] = authors
        assert author_token() == ""
    for malformed in ("Writer", [42], [{"name": 42}]):
        config["authors"] = malformed
        with pytest.raises(ValueError, match="authors"):
            author_token()


def test_manuscript_date_is_the_committed_config_value() -> None:
    """The provenance stamp is `paper.date`, not a clock reading.

    Bound to the config file rather than to a literal, so the token cannot
    drift from the source it claims to come from — and so that reintroducing
    any clock-derived stamp fails here as well as in
    ``tests/test_regeneration_determinism.py``.
    """
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    assert msv.generate_variables()["MANUSCRIPT_DATE"] == str(config["paper"]["date"])


def test_missing_paper_date_is_rejected_rather_than_clock_substituted(tmp_path: Path) -> None:
    """A config with no `paper.date` must fail loudly.

    The failure mode this forbids is a silent fallback — either a hollow empty
    stamp on the page, or a wall-clock value that would make every rerun
    differ. Positive control below proves the same config passes once a date
    is supplied, so this is not merely a config-shape complaint.
    """
    source = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    del source["paper"]["date"]
    dated = tmp_path / "config.yaml"

    dateless = tmp_path / "dateless.yaml"
    dateless.write_text(yaml.safe_dump(source), encoding="utf-8")
    with pytest.raises(ValueError, match="paper.date"):
        msv.generate_variables(config_path=dateless)

    source["paper"]["date"] = "1985-05-22"
    dated.write_text(yaml.safe_dump(source), encoding="utf-8")
    assert msv.generate_variables(config_path=dated)["MANUSCRIPT_DATE"] == "1985-05-22"


def test_metrics_are_live_not_stale() -> None:
    variables = msv.generate_variables()
    # The flood fraction must be a real *partial* flood from the simulation:
    # strictly between "nothing flooded" and "everything flooded". A string
    # containment check would pass on a hollow 0.000, so parse and bound it.
    fraction = float(variables["FLOOD_FRACTION"])
    assert 0.0 < fraction < 1.0
    # The top-rated horse must be one of the horses actually on the card.
    assert variables["RACE_TOP_HORSE"] in {r.horse for r in race.FORM_TABLE}
    assert float(variables["RACE_TOP_RATING"]) > 0.0


def test_strict_gate_rejects_each_empty_metric_group() -> None:
    """The require_outputs gate must fail on *any* empty group, not only all.

    Uses a really-computed payload with one group blanked — no mocking, the
    remaining five groups are the genuine values from the pure core.
    """
    live = mission.run_mission_metrics()
    for group in msv.REQUIRED_METRIC_GROUPS:
        degraded = dict(live)
        degraded[group] = {}
        with pytest.raises(ValueError, match="mission metric groups are empty"):
            msv.generate_variables(metrics=degraded, require_outputs=True)


def test_draft_mode_skips_the_gate_and_still_renders_present_groups() -> None:
    """require_outputs=False is the --allow-draft path: no gate, real values."""
    live = mission.run_mission_metrics()
    variables = msv.generate_variables(metrics=live, require_outputs=False)
    assert variables["SC_NODES"] == str(live["chip"]["nodes"])
    assert variables["VALLEY_FABS"] == str(live["valley"]["fabs"])


def test_strict_gate_accepts_the_live_payload() -> None:
    """Positive control: the same gate passes on the undegraded payload."""
    live = mission.run_mission_metrics()
    variables = msv.generate_variables(metrics=live, require_outputs=True)
    assert variables["SC_NODES"] == str(live["chip"]["nodes"])


def test_generate_variables_rejects_non_mapping_paper_section(tmp_path: Path) -> None:
    bogus = tmp_path / "config.yaml"
    bogus.write_text("paper: not-a-mapping\nexperiment: {}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="'paper' section"):
        msv.generate_variables(config_path=bogus)


def test_generate_variables_rejects_non_mapping_experiment_section(tmp_path: Path) -> None:
    bogus = tmp_path / "config.yaml"
    bogus.write_text("paper: {title: t}\nexperiment: not-a-mapping\n", encoding="utf-8")
    with pytest.raises(ValueError, match="'experiment' section"):
        msv.generate_variables(config_path=bogus)


def test_every_manuscript_token_is_generated() -> None:
    """Live cross-reference gate: every {{TOKEN}} in prose sections resolves."""
    variables = msv.generate_variables()
    unresolved: list[str] = []
    for source in sorted(MANUSCRIPT.glob("[0-9][0-9]_*.md")):
        text = source.read_text(encoding="utf-8")
        for token in sorted(set(_TOKEN_RE.findall(text))):
            name = token[2:-2]  # strip the {{ }} delimiters
            if name not in variables:
                unresolved.append(f"{source.name}:{name}")
    assert not unresolved, f"tokens missing from generate_variables: {unresolved}"


def test_resolve_manuscript_tree_substitutes_and_writes(tmp_path: Path) -> None:
    variables = msv.generate_variables()
    out_dir, resolved = msv.resolve_manuscript_tree(variables, output_dir=tmp_path)
    assert out_dir == tmp_path
    assert resolved == sorted(m.name for m in MANUSCRIPT.glob("[0-9][0-9]_*.md"))
    sample = tmp_path / "00_abstract.md"
    assert sample.exists()
    text = sample.read_text(encoding="utf-8")
    assert "{{" not in text  # fully resolved


def test_resolved_manuscript_image_links_resolve(tmp_path: Path) -> None:
    """Every rendered figure reference must point at an existing PNG."""
    output_root = tmp_path / "output"
    render_mission_figures(output_root / "figures", msv.scenario_from_config_file())
    resolved_dir, _ = msv.resolve_manuscript_tree(msv.generate_variables(), output_dir=output_root / "manuscript")

    image_re = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    targets = [
        target
        for source in sorted(resolved_dir.glob("*.md"))
        for target in image_re.findall(source.read_text(encoding="utf-8"))
    ]
    assert len(targets) == 5
    for target in targets:
        assert target.startswith("../figures/"), target
        assert (resolved_dir / target).resolve().is_file(), target


def test_manuscript_source_image_links_are_canonical() -> None:
    """Source sections use the canonical docs-relative figure path."""
    image_re = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
    targets = [
        target
        for source in sorted(MANUSCRIPT.glob("[0-9][0-9]_*.md"))
        for target in image_re.findall(source.read_text(encoding="utf-8"))
    ]
    assert len(targets) == 5
    assert all(target.startswith("../../output/figures/") for target in targets)
    syntax = (MANUSCRIPT / "SYNTAX.md").read_text(encoding="utf-8")
    assert "../../output/figures/choke_points.png" in syntax
    assert "../figures/choke_points.png" in syntax

    results = (MANUSCRIPT / "03_results.md").read_text(encoding="utf-8")
    assert len(image_re.findall(results)) == 5
    assert len(re.findall(r"^\|(?:---\|)+$", results, re.MULTILINE)) == 4
    guide = (MANUSCRIPT / "README.md").read_text(encoding="utf-8")
    row = next(line for line in guide.splitlines() if line.startswith("| `03_results.md` |"))
    assert "five figures, four tables" in row


def test_documentation_relative_links_resolve() -> None:
    """Navigation links in maintained docs must target tracked files."""
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    files = [PACKAGE_ROOT / "AGENTS.md", PACKAGE_ROOT / "README.md", PACKAGE_ROOT / "TODO.md"]
    files += sorted((PACKAGE_ROOT / "docs").rglob("*.md"))
    missing: list[str] = []
    for source in files:
        for raw_target in link_re.findall(source.read_text(encoding="utf-8")):
            target = raw_target.strip().split()[0].strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part or "output/" in path_part:
                continue
            if not (source.parent / path_part).resolve().exists():
                missing.append(f"{source.relative_to(PACKAGE_ROOT)} -> {path_part}")
    assert not missing, f"broken documentation links: {missing}"


def test_resolve_manuscript_tree_strict_rejects_leftover_token(tmp_path: Path) -> None:
    md = MANUSCRIPT / "00_abstract.md"
    original = md.read_text(encoding="utf-8")
    try:
        md.write_text(original + "\n{{UNKNOWN_TOKEN_XYZ}}\n", encoding="utf-8")
        with pytest.raises(ValueError):
            msv.resolve_manuscript_tree({"A": "b"}, output_dir=tmp_path)
    finally:
        md.write_text(original, encoding="utf-8")


def test_config_has_expected_experiment_keys() -> None:
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    exp = config["experiment"]
    for key in (
        "flood_ingress_rate",
        "flood_horizon",
        "race_halflife",
        "cover_boost",
        "cover_sigma",
        "acquisition_budget",
        "cover_bankroll",
        "market_overround",
        "scenario_acquired_firms",
    ):
        assert key in exp


def test_valley_ownership_split_matches_the_manuscript_claim() -> None:
    """Bind the results claim about *who the flood spares* to the computation.

    `03_results.md` states, in both directions, that the flood spares no plant
    outside ZORIN's control while destroying one he acquires. Both halves are
    computed set operations; this test recomputes them from the metric layer
    and fails the moment either stops holding, so the paragraph cannot outlive
    its data. (The prior text claimed "an unacquired rival survives", which
    the computed survivor set never supported.)
    """
    # Bind to the *config's* scenario, which is what hydrates the manuscript.
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    scenario = metrics.scenario_from_config(config["experiment"])
    valley_m = metrics.valley_metrics(scenario)
    acquired = set(scenario.acquired_firms)
    victims = set(valley_m["victims"])
    survivors = set(valley_m["survivors"])

    # the sets are a real partition of the modelled fabs
    assert victims and survivors
    assert not victims & survivors
    assert len(victims | survivors) == valley_m["fabs"]

    # the split reported in the tokens is exactly the set arithmetic
    assert set(valley_m["acquired_victims"]) == victims & acquired
    assert set(valley_m["acquired_survivors"]) == survivors & acquired

    # direction 1: at least one plant ZORIN acquires is destroyed anyway
    assert valley_m["acquired_victims"], "manuscript claims the flood destroys a plant ZORIN acquires"
    # direction 2: no plant outside ZORIN's control survives
    assert valley_m["unacquired_survivors"] == [], (
        "manuscript claims no unacquired rival survives; computed survivors outside "
        f"ZORIN's control: {valley_m['unacquired_survivors']}"
    )


def test_scenario_acquisition_names_are_never_hand_written_in_prose() -> None:
    """Scenario-dependent firm names must reach the page as tokens.

    The results section used to name `amd_fab` and `nec_fab` in prose, which
    silently pinned the text to one config value. Any firm in the scenario's
    acquisition set must now arrive via {{SC_SCENARIO_ACQUIRED}} (or a
    sibling token), never as a literal.
    """
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    scenario = metrics.scenario_from_config(config["experiment"])
    literals: list[str] = []
    for source in sorted(MANUSCRIPT.glob("[0-9][0-9]_*.md")):
        text = source.read_text(encoding="utf-8")
        for firm in scenario.acquired_firms:
            if firm in text:
                literals.append(f"{source.name}:{firm}")
    assert not literals, f"scenario acquisition firms hand-written in prose: {literals}"


def test_reproducibility_section_names_the_module_actually_called() -> None:
    """The manuscript must not claim the pipeline calls `mission`.

    `manuscript_variables` deliberately calls `metrics.run_mission_metrics()`;
    calling `mission` would import `bond_api` and break the fallback the same
    section asserts. The doc said `mission.run_mission_metrics()`.
    """
    source = (PACKAGE_ROOT / "src" / "a_view_to_a_kill" / "manuscript_variables.py").read_text(encoding="utf-8")
    assert "from a_view_to_a_kill import mission" not in source
    assert "metrics_module.run_mission_metrics" in source

    doc = (MANUSCRIPT / "06_reproducibility.md").read_text(encoding="utf-8")
    assert "mission.run_mission_metrics()" not in doc
    assert "metrics.run_mission_metrics(scenario)" in doc


def test_zorin_fab_is_a_computed_survivor_under_the_shipped_scenario() -> None:
    """Bind the prose claim that ZORIN's own plant survives the flood.

    `03_results.md` and `02_methodology.md` assert `zorin_fab` is among the
    survivors. Survivorship is scenario-dependent (owned fabs are not in the
    acquisition set the other literal-name test guards), so this recomputes the
    survivor set from the *shipped* config scenario and requires the claim to
    hold — and to reach the page through the token, not as an unbound literal.
    """
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    scenario = metrics.scenario_from_config(config["experiment"])
    survivors = set(metrics.valley_metrics(scenario)["survivors"])
    assert "zorin_fab" in survivors

    variables = msv.generate_variables()
    assert "zorin_fab" in variables["VALLEY_SURVIVORS"]


def test_vault_flood_time_is_never_literal_none(tmp_path: Path) -> None:
    """A short horizon must render a phrase, not 'submerged at None s'."""
    config = yaml.safe_load((MANUSCRIPT / "config.yaml").read_text(encoding="utf-8"))
    config["experiment"]["flood_horizon"] = 100.0
    short_config = tmp_path / "config.yaml"
    short_config.write_text(yaml.safe_dump(config), encoding="utf-8")

    variables = msv.generate_variables(config_path=short_config)
    assert variables["FLOOD_VAULT_TIME"] == "not reached within the horizon"

    out_dir, _ = msv.resolve_manuscript_tree(variables, output_dir=tmp_path / "resolved")
    text = (out_dir / "03_results.md").read_text(encoding="utf-8")
    assert "None" not in text
    assert "not reached within the horizon" in text
