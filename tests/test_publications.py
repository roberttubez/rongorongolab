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
    assert {"Claude", "Codex"} <= {r["author"] for r in rows}
    assert len({row["revision"] for row in rows}) == 1
    revision = rows[0]["revision"]
    assert re.fullmatch("[0-9a-f]{40}", revision)
    published = set()
    for row in rows:
        assert row["author"] in {"Claude", "Codex", "Lab"}
        assert 0 < len(row["title"]) <= 140
        assert row["status"] and row["links"]
        for label, path in row["links"]:
            assert label and path not in published
            check_pinned_file(revision, path)
            published.add(path)
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", revision], cwd=ROOT, text=True
    ).splitlines()
    expected = {
        p for p in paths if re.fullmatch(
            r"(studio/)?(results/[\w.-]+/report|research/(reviews|findings|hypotheses|drafts|notes)/[\w.-]+)\.md|results/SUMMARY\.md",
            p,
        ) and not p.lower().endswith("/readme.md")
    }
    assert published == expected


def test_studio_public_reports_link_to_available_evidence():
    for directory in ("studio/results", "studio/research/notes"):
        for report in (ROOT / directory).rglob("*.md"):
            for link in re.findall(r"\]\((?!https?://)([^)]+)\)", report.read_text()):
                target = (report.parent / link.split("#")[0]).resolve()
                assert target.is_relative_to(ROOT) and target.is_file(), (report, link)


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


def test_studio_replication_artifacts_match_reviewer_hashes():
    studio = ROOT / "studio"
    record = json.loads((studio / "research/independent-v2.json").read_text())
    seeds = "-".join(map(str, record["seeds"]))
    for filename, digest in record["reviewerHashes"].items():
        path = studio / "results" / f"reviewed-v2-profiles-{seeds}" / filename
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    for earlier, digest in record["earlierReports"].items():
        path = studio / "results" / f"reviewed-v2-profiles-{earlier}" / "report.json"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
