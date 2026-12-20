"""Test A applied to Rongorongo: where do the tablets fall among known languages?"""

from __future__ import annotations

import json
import random
from collections import defaultdict

import numpy as np

from ..classify import ReferenceCloud, build_reference, knn_votes, typicality
from ..corpus.languages import GROUPS
from ..corpus.rongorongo import VERSIONS, load_corpus
from ..results import latest, mark_latest, new_run, save
from ..stats import FEATURES, bootstrap_features, feature_vector
from .common import GROUP_LABEL, load_languages


def run_structural(seed: int = 0, n_tokens: int = 1500, n_ref: int = 150, n_ror: int = 200,
                   k: int = 25) -> str:
    cfg = dict(seed=seed, n_tokens=n_tokens, n_ref=n_ref, n_ror=n_ror, k=k)
    run = new_run("structural", cfg)
    rng = random.Random(seed)
    langs = load_languages()

    # 1. descriptive: plain features, length-matched, no distortion
    describe = {}
    for code, c in langs.items():
        m = bootstrap_features(c, n_tokens, 40, rng)
        describe[code] = {"group": c.group, "mean": m.mean(0).tolist(), "sd": m.std(0).tolist()}
    ror = {v: load_corpus(v) for v in VERSIONS}
    for v, c in ror.items():
        m = bootstrap_features(c, n_tokens, 40, rng)
        describe[f"rongorongo_{v}"] = {"group": "rongorongo", "mean": m.mean(0).tolist(),
                                       "sd": m.std(0).tolist()}

    # 2. classification against distortion-augmented reference clouds (full texts)
    cloud = build_reference(langs, n_tokens, n_ref, rng, distort=True)
    classified = {}
    for v, c in ror.items():
        gvotes, lvotes, dists, wins = defaultdict(list), defaultdict(float), [], defaultdict(int)
        xs = []
        for _ in range(n_ror):
            x = feature_vector(c.subsample(n_tokens, rng).unit_lines())
            xs.append(x)
            lv, gv, d = knn_votes(cloud, x, k)
            for g in GROUPS:
                gvotes[g].append(gv.get(g, 0.0))
            for l, s in lv.items():
                lvotes[l] += s / n_ror
            wins[max(gv, key=gv.get)] += 1
            dists.append(d)
        top = max(lvotes, key=lvotes.get)
        cloud_rows = cloud.raw[[i for i, l in enumerate(cloud.langs) if l == top]]
        z = (np.mean(xs, 0) - cloud_rows.mean(0)) / cloud_rows.std(0).clip(1e-9)
        atypical = sorted(zip(FEATURES, z.tolist()), key=lambda kv: -abs(kv[1]))
        classified[v] = {
            "atypical_vs_nearest": {"language": top, "z": atypical},
            "group_share": {g: float(np.mean(gvotes[g])) for g in GROUPS},
            "group_share_ci95": {g: [float(np.percentile(gvotes[g], 2.5)),
                                     float(np.percentile(gvotes[g], 97.5))] for g in GROUPS},
            "group_wins": {g: wins[g] / n_ror for g in GROUPS},
            "top_languages": sorted(lvotes.items(), key=lambda kv: -kv[1])[:6],
            "typicality_percentile": typicality(cloud, float(np.median(dists)), k),
            "without_repetition": _ablation(cloud, xs, k, REPETITION),
        }
    out = {"features": FEATURES, "describe": describe, "classified": classified}
    save(run, "structural.json", out)
    save(run, "report.md", report(out, cfg))
    mark_latest(run, "structural")
    return str(run)


REPETITION = {"rep1", "rep2", "rep1_excess", "rep2_excess"}


def _ablation(cloud: ReferenceCloud, xs: list, k: int, drop: set[str]) -> dict:
    """Re-classify with some features removed (sensitivity check)."""
    keep = np.array([f not in drop for f in FEATURES])
    raw = cloud.raw[:, keep]
    sub = ReferenceCloud(raw, cloud.langs, cloud.groups, raw.mean(0), raw.std(0).clip(1e-9),
                         cloud.n_tokens)
    shares, dists = defaultdict(list), []
    for x in xs:
        _, gv, d = knn_votes(sub, x[keep], k)
        for g in GROUPS:
            shares[g].append(gv.get(g, 0.0))
        dists.append(d)
    return {"dropped": sorted(drop),
            "group_share": {g: float(np.mean(v)) for g, v in shares.items()},
            "typicality_percentile": typicality(sub, float(np.median(dists)), k)}


def _benchmark_line() -> str:
    b = latest("benchmark")
    if not b or not (b / "structural.json").exists():
        return ("> **No validated benchmark found.** Run `rongolab benchmark` first; until then "
                "these numbers have no known reliability.")
    s = json.loads((b / "structural.json").read_text())["summary"]["distorted"]
    lolo = s["group_ok_lolo"]
    return (f"> Validation (`{b.name}`, distorted scripts): group identified with own language "
            f"removed {lolo['mean']:.2f} [{lolo['ci95'][0]:.2f}, {lolo['ci95'][1]:.2f}] "
            f"(chance 0.33); language identified {s['lang_ok']['mean']:.2f} (chance 0.06).")


def report(out: dict, cfg: dict) -> str:
    feats = out["features"]
    show = ["h1", "h_cond", "log_types", "top50_cov", "zipf_slope", "rep1_excess", "rep2_excess",
            "rep3gram", "rep5gram"]
    md = ["# Test A: structural similarity", "", _benchmark_line(), "",
          f"Samples of {cfg['n_tokens']} tokens. Rongorongo is compared with reference clouds in "
          "which each language is written in many random fake scripts (with logograms, "
          "ligatures, allographs), so script conventions are not mistaken for language.", "",
          "## Group vote for Rongorongo", "",
          "| Transcription | Polynesian | South American | Control | Typicality |",
          "|---|---|---|---|---|"]
    for v, r in out["classified"].items():
        cells = [f"{r['group_share'][g]:.2f} [{r['group_share_ci95'][g][0]:.2f}–{r['group_share_ci95'][g][1]:.2f}]"
                 for g in GROUPS]
        md.append(f"| {v} | " + " | ".join(cells) + f" | {r['typicality_percentile']:.0f} |")
    md += ["", "Shares are prior-balanced k-NN votes (each group has equal prior mass), mean and "
           "95% range over subsamples. **Typicality** is the percentile of Rongorongo's distance to "
           "its nearest neighbours among the reference samples' own distances: around 50 is "
           "typical; above 95 means no reference language resembles the tablets well, and the "
           "group vote should not be trusted.", "", "Nearest languages:", ""]
    for v, r in out["classified"].items():
        md.append(f"* **{v}**: " + ", ".join(f"{l} {s:.2f}" for l, s in r["top_languages"]))
    md += ["", "Sensitivity: the same vote with the four repetition features removed:", "",
           "| Transcription | Polynesian | South American | Control | Typicality |", "|---|---|---|---|---|"]
    for v, r in out["classified"].items():
        a = r["without_repetition"]
        md.append(f"| {v} | " + " | ".join(f"{a['group_share'][g]:.2f}" for g in GROUPS)
                  + f" | {a['typicality_percentile']:.0f} |")
    md += ["", "What makes the tablets atypical: features furthest from the nearest language's "
           "cloud (z-scores; positive = Rongorongo higher):", ""]
    for v, r in out["classified"].items():
        a = r["atypical_vs_nearest"]
        md.append(f"* **{v}** vs {a['language']}: " + ", ".join(f"{f} {z:+.1f}" for f, z in a["z"][:4]))
    md += ["", "## Descriptive features (no fake-script distortion)", "",
           "| Text | " + " | ".join(show) + " |", "|---" * (len(show) + 1) + "|"]
    order = sorted(out["describe"].items(), key=lambda kv: (kv[1]["group"] != "rongorongo", kv[1]["group"]))
    for name, d in order:
        cells = [f"{d['mean'][feats.index(f)]:.2f}" for f in show]
        md.append(f"| {name} ({GROUP_LABEL.get(d['group'], 'Rongorongo')}) | " + " | ".join(cells) + " |")
    md.append("")
    return "\n".join(md)
