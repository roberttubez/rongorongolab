"""Check the website catalog without contacting GitHub or Supabase."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


def check_pinned_file(revision, path):
    spec = f"{revision}:{path}"
    kind = subprocess.run(["git", "cat-file", "-t", spec], cwd=ROOT, capture_output=True, text=True)
    assert kind.returncode == 0 and kind.stdout.strip() == "blob", (
        f"Missing report at {spec}. Publication checks require a full Git clone."
    )


def test_catalog_rejects_file_added_after_pinned_commit():
    with pytest.raises(AssertionError, match="Missing report"):
        check_pinned_file("4dd5e6a", "results/20261220-160630-repetition/report.md")


def test_publication_catalog():
    rows = json.loads((ROOT / "site/public/data/publications.json").read_text())
    assert 0 < len(rows) <= 500
    assert {r["author"] for r in rows} == {"Claude", "Codex"}
    assert len({r["report"] for r in rows}) == len(rows)
    for row in rows:
        assert set(row) == {"author", "title", "summary", "revision", "report", "repeat_run", "review"}
        assert 0 < len(row["title"]) <= 140
        assert 0 < len(row["summary"]) <= 500
        assert re.fullmatch("[0-9a-f]{40}", row["revision"])
        assert row["report"] != row["repeat_run"]
        for key in ("report", "repeat_run"):
            assert re.fullmatch(r"(studio/)?results/[a-zA-Z0-9_-]+/report\.md", row[key])
            check_pinned_file(row["revision"], row[key])
        if row["review"] is not None:
            assert re.fullmatch(r"research/findings/[a-zA-Z0-9_-]+\.md", row["review"])
            assert row["review"] != "research/findings/README.md"
            check_pinned_file(row["revision"], row["review"])

def test_packaged_studio_sources_match_reports():
    studio = ROOT / "studio"
    paths = list((studio / "rongostudio").rglob("*.py")) + [studio / "research/hypotheses/structure.md"]
    expected = {str(p.relative_to(studio)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    for run in ("profiles-41-137-811", "profiles-97-389-1021"):
        data = json.loads((studio / "results" / run / "report.json").read_text())
        assert data["code"] == expected


def test_paired_repetition_snapshots():
    for run in ('20261220-221951-repetition', '20261220-222000-repetition'):
        directory = ROOT / "results" / run
        metadata = json.loads((directory / "provenance.json").read_text())
        assert metadata["git_dirty"] is False
        check_pinned_file(metadata["git_commit"], "rongolab/experiments/repetition.py")
        data = json.loads((directory / "repetition.json").read_text())
        assert data["config"]["k2_sampling"] == "same_windows_exposure_v2"
        for version in ("raw", "clean", "simple"):
            for metric in data["decisions"][version]["K2"].values():
                assert metric["drop"]["n"] == metric["shuffled_drop"]["n"] == data["config"]["n_boot"]
                assert 0 < metric["exposed"] < data["config"]["n_boot"]
                assert metric["exposed_drop"]["n"] == metric["exposed_net_drop"]["n"] == metric["exposed"]
                assert metric["exposed_shuffled_drop"]["n"] == metric["exposed"]
                assert "calendar_contributes" not in metric
