"""Check the website catalog without contacting GitHub or Supabase."""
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
