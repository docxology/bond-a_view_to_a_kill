"""The copy under ``vendor/`` is a dependency, not a fork.

It must match its recorded provenance.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENDOR_SCRIPT = ROOT / "scripts" / "vendor.py"
SHA = "a" * 40


def _vendor_module() -> ModuleType:
    name = "vendor_cli_test"
    spec = importlib.util.spec_from_file_location(name, VENDOR_SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _source_checkout(tmp_path: Path) -> Path:
    source = tmp_path / "upstream"
    (source / "src" / "pkg").mkdir(parents=True)
    (source / "src" / "pkg" / "__init__.py").write_text("VALUE = 1\n", encoding="utf-8")
    (source / "pyproject.toml").write_text('[project]\nname = "pkg"\n', encoding="utf-8")
    return source


def test_vendored_copies_match_their_provenance(tmp_path: Path) -> None:
    """A change inside ``vendor/`` splits the copy from upstream; this fails."""
    result = subprocess.run(
        [sys.executable, str(VENDOR_SCRIPT), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    _check_documentation_refresh(tmp_path, "bond-api", ("TODO.md",))


def _check_documentation_refresh(tmp_path: Path, package: str, documents: tuple[str, ...]) -> None:
    """A fresh copy must reproduce the linked docs and both provenance files."""
    original = ROOT / "vendor" / package
    record = json.loads((original / "PROVENANCE.json").read_text(encoding="utf-8"))
    assert set(documents) <= set(record["copied_paths"])
    assert set(documents) <= record["sha256"].keys()

    # Exercise the real CLI against an isolated source and an empty destination.
    script = tmp_path / package / "scripts" / "vendor.py"
    script.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / "scripts" / "vendor.py", script)
    source = shutil.copytree(
        original,
        tmp_path / "upstream" / package,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info", "build", "PROVENANCE.json", "VENDOR.md"),
    )
    refresh = [
        sys.executable,
        str(script),
        "--refresh",
        "--package",
        package,
        "--from",
        str(source),
        "--sha",
        record["sha"],
    ]
    subprocess.run(refresh, check=True)
    copy = script.parents[1] / "vendor" / package
    for name in (*documents, "PROVENANCE.json", "VENDOR.md"):
        assert (copy / name).read_bytes() == (original / name).read_bytes()

    # An old destination must never mask missing upstream documentation.
    missing = documents[0]
    (source / missing).unlink()
    result = subprocess.run(refresh, capture_output=True, text=True)
    assert result.returncode != 0 and "missing required documentation" in result.stderr

    # Re-sealing the checker must also refuse incomplete documentation records.
    record["copied_paths"].remove(missing)
    (copy / "PROVENANCE.json").write_text(json.dumps(record), encoding="utf-8")
    for mode in ("--check", "--refresh"):
        result = subprocess.run([sys.executable, str(script), mode], capture_output=True, text=True)
        assert result.returncode != 0 and missing in result.stdout + result.stderr


@pytest.mark.parametrize("package", ["../escape", "/tmp/escape", "nested/pkg", "..", ""])
def test_refresh_rejects_unsafe_package_names(tmp_path: Path, package: str) -> None:
    vendor = _vendor_module()
    vendor.VENDOR_ROOT = tmp_path / "vendor"
    source = _source_checkout(tmp_path)

    with pytest.raises(SystemExit, match="package must be a single safe"):
        vendor.refresh_from(package, source, SHA, None, None)
    assert not vendor.VENDOR_ROOT.exists()
    assert not (tmp_path / "escape").exists()


@pytest.mark.parametrize("module_path", ["../outside", "/tmp/outside", ".", ""])
def test_refresh_rejects_escaping_module_paths(tmp_path: Path, module_path: str) -> None:
    vendor = _vendor_module()
    vendor.VENDOR_ROOT = tmp_path / "vendor"
    source = _source_checkout(tmp_path)

    with pytest.raises(SystemExit, match="module_path"):
        vendor.refresh_from("pkg", source, SHA, None, module_path)
    assert not vendor.VENDOR_ROOT.exists()
    assert not (tmp_path / "outside").exists()


def test_refresh_rejects_a_symlinked_module_tree_outside_source(tmp_path: Path) -> None:
    vendor = _vendor_module()
    vendor.VENDOR_ROOT = tmp_path / "vendor"
    source = _source_checkout(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "__init__.py").write_text("VALUE = 2\n", encoding="utf-8")
    linked_tree = source / "src" / "pkg"
    (linked_tree / "__init__.py").unlink()
    linked_tree.rmdir()
    linked_tree.symlink_to(outside, target_is_directory=True)

    with pytest.raises(SystemExit, match="resolves outside"):
        vendor.refresh_from("pkg", source, SHA, None, "src/pkg")
    assert not vendor.VENDOR_ROOT.exists()


def test_manifest_load_rejects_traversing_module_path(tmp_path: Path) -> None:
    vendor = _vendor_module()
    directory = tmp_path / "vendor" / "pkg"
    directory.mkdir(parents=True)
    manifest_path = directory / "PROVENANCE.json"
    manifest_path.write_text(
        json.dumps(
            {
                "package": "pkg",
                "module_path": "../outside",
                "source_repository": "docxology/pkg",
                "sha": SHA,
                "copied_paths": [],
                "sha256": {},
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(SystemExit, match="module_path"):
        vendor.Manifest.load(manifest_path)


def test_valid_refresh_stays_inside_the_vendor_root(tmp_path: Path) -> None:
    vendor = _vendor_module()
    vendor.VENDOR_ROOT = tmp_path / "vendor"
    source = _source_checkout(tmp_path)

    assert vendor.refresh_from("pkg", source, SHA, "docxology/pkg", "src/pkg") == 0

    copied = vendor.VENDOR_ROOT / "pkg" / "src" / "pkg" / "__init__.py"
    assert copied.is_file()
    manifest = vendor.Manifest.load(vendor.VENDOR_ROOT / "pkg" / "PROVENANCE.json")
    assert manifest.module_path == "src/pkg"
    assert vendor.check_one(manifest) == []
