import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import { catalog, category } from "./catalog.mjs";

const revision = "a".repeat(40);
const sources = [
  "results/next-run/report.md",
  "studio/results/next-run/report.md",
  "research/drafts/2026-12-21-v0.2.md",
  "research/reviews/new.md",
  "studio/research/findings/new.md",
  "research/hypotheses/new.md",
];
test("either researcher can add reports without catalog entries", () => {
  const paths = new Map(sources.map(path => [path, revision]));
  const rows = catalog(revision, paths, [], (_, path) =>
    "<!-- author: " + (path.startsWith("studio/") ? "Codex" : "Claude") + " -->\n# Field report");
  assert.equal(rows.length, sources.length);
  assert.deepEqual([...new Set(rows.map(row => row.author))].sort(), ["Claude", "Codex"]);
  assert.ok(rows.every(row => row.title === "Field report" && row.revision === revision));
  assert.ok(rows.every(row => !row.status.toLowerCase().includes("verified")));
});
test("private files, traversal and unrecognized formats stay outside the index", () => {
  for (const path of ["research/findings/README.md", "results/../report.md", "studio/archive/report.md",
    "results/run/secret.json", "results/run/index.html", "research/drafts/a/extra.md", ".env"]) {
    assert.equal(category(path), null);
  }
  assert.throws(() => catalog("main", new Map(), []), /revision/);
  assert.throws(() => catalog(revision, new Map(), []), /No research/);
});
test("changed sources lose earlier review claims, missing sources never create dead links", () => {
  const group = JSON.parse(readFileSync(new URL("./collections.json", import.meta.url)))
    .find(row => row.links[0][1].startsWith("research/findings/"));
  const path = group.links[0][1];
  const rows = catalog(revision, new Map([[path, revision]]), [group], () => "# Revised text");
  assert.equal(rows.length, 1);
  assert.equal(rows[0].status, "Finding");
  assert.equal(rows[0].links.length, 1);
  assert.throws(() => catalog(revision, new Map([[path, revision]]), [group, group]), /duplicate/);
});
test("a long draft keeps its end-of-document author credit", () => {
  const path = "research/drafts/2026-12-21-H6-south-american-influence.md";
  const [row] = catalog("ea752700317f113424382db49a2108ca46b33a05", new Map([[path, revision]]), []);
  assert.equal(row.author, "Claude");
  assert.equal(row.status, "Draft");
  assert.match(row.title, /^H6/);
});
