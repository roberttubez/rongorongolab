"""Independent H4 audit. Run with python -m rongolab.experiments.h4_review SEED_2_RUN_ID."""
import json
import sys

import numpy as np

from ..paths import RESULTS
from ..results import new_run, save

ORIGINAL = ["20261220-160630-repetition", "20261220-160640-repetition"]
VERSIONS = ("raw", "clean", "simple")
MEASURES = ("rep1_excess", "rep2_excess")
GENRES = ("rap", "mri_chant", "haw_chant", "quz_ritual", "fin_chant")


def quantiles(values):
    """Return lower endpoint, median, upper endpoint in that order."""
    return np.quantile(values, [0.025, 0.5, 0.975]).tolist()


def k1(replicates, version):
    # Jobs have independent, key-specific RNG streams. Pair i with i, as registered.
    key = "rep2_excess"
    denominator = np.array(replicates[f"tablets/{version}/unmasked"]["real"][key])
    assert np.all(denominator > 0)
    out = {}
    for code in ("quz_ritual", "fin_chant"):
        numerator = np.array(replicates[f"ref/{code}/syllable"]["real"][key])
        assert numerator.shape == denominator.shape
        out[code] = quantiles(numerator / denominator)
    return out


def composition_contrast(real, shuffled):
    """Above-chance amount retained minus amount lost on the additive scale."""
    return (shuffled - 1) - (real - shuffled)


def audit(run_id, seed):
    path = RESULTS / run_id
    reps = json.loads((path / "replicates.json").read_text())
    ratios = {v: k1(reps, v) for v in VERSIONS}
    # Only now open the claimant's estimates to check agreement.
    data = json.loads((path / "repetition.json").read_text())
    if "k2_sampling" in data["config"]:
        raise ValueError("This historical audit expects the original independent-window runs at 2eb75e6.")
    assert data["config"]["seed"] == seed
    summary = data["summary"]
    assert all(row["substitution_invariant"] for row in summary.values())
    for name, row in reps.items():
        for source, series in row.items():
            if series is None:
                continue
            for metric, values in series.items():
                if source == "distorted" and metric not in MEASURES:
                    continue
                field = metric if source == "real" else f"{metric}_{source}"
                a = np.asarray(values, float)
                assert len(a) == (300 if "/loo_" in name else 1000)
                check_interval(a[np.isfinite(a)], summary[name][field])
        for metric in MEASURES:
            a, b = (np.array(row[s][metric]) for s in ("real", "shuffled"))
            check_interval(a[b > 0] / b[b > 0], summary[name][metric + "_adjacency_ratio"])

    refs = list(data["texts"])
    pol = [c for c in refs if data["texts"][c]["group"] == "polynesian"]
    fields = ("rep1", "rep2", "rep1_excess_shuffled", "rep2_excess_adjacency_ratio")

    def span(keys, k):
        medians = [summary[name][k]["median"] for name in keys]
        return [min(medians), max(medians)]

    spans = {label: {k: span([f"ref/{c}/syllable" for c in codes], k) for k in fields}
             for label, codes in (("all", refs), ("polynesian", pol),
                                  ("polynesian_udhr", [c for c in pol if c not in GENRES]))}
    top = max(pol, key=lambda c: summary[f"ref/{c}/syllable"]["rep1"]["median"])
    results = {}
    for v in VERSIONS:
        name = f"tablets/{v}/unmasked"
        t = summary[name]
        d = data["decisions"][v]
        for code, field in zip(GENRES[-2:], ("R_SA_rep2", "R_C_rep2")):
            np.testing.assert_allclose(ratios[v][code], endpoints(d["K1"][field]), rtol=1e-12)
        # Literal overlap, excluding disjoint intervals entirely above the tablets.
        hits = [c for c in GENRES if all(
            t[k]["lo"] <= summary[f"ref/{c}/word"][k]["hi"] and
            t[k]["hi"] >= summary[f"ref/{c}/word"][k]["lo"] for k in MEASURES)]
        assert bool(hits) == d["K5"]["compatible_any"]
        r4 = endpoints(d["rule4"]["kalevala_vs_best_polynesian_rep2"])
        decisions = {
            "K1_SA_control": [x[2] < 0.5 for x in ratios[v].values()],
            "S1": d["S1"]["genre_sufficient"],
            "G1_counts": [d["G1"]["n_positive"][k] for k in MEASURES],
            "K2_contributes": [d["K2"][k]["calendar_contributes"] for k in MEASURES],
            "K2_explains": [d["K2"][k]["calendar_explains"] for k in MEASURES],
            "K3": [d["K3"][k]["persists"] for k in MEASURES],
            "K4": d["K4"]["count_like"], "K5": bool(hits),
            "K6": [d["K6"][k]["sequential"] for k in MEASURES],
            "rule4_includes_unity": r4[0] <= 1 <= r4[2],
        }
        a = reps[name]["real"]
        b = reps[name]["shuffled"]
        loo = [n for n in summary if n.startswith(f"tablets/{v}/loo_")]
        # Recover the per-replicate chance factor without dividing marginal medians.
        assert min(a["rep2_excess"]) > 0
        for code, base in zip(GENRES[1:], ("mri", "haw", "quz", "fin")):
            for k in MEASURES:
                genre = np.array(reps[f"ref/{code}/syllable"]["real"][k])
                udhr = np.array(reps[f"ref/{base}/syllable"]["real"][k])
                check_interval(genre - udhr, d["G1"]["delta"][code][k])
        for k in MEASURES:
            mask = reps[f"tablets/{v}/calendar_masked"]["real"][k]
            check_interval(np.subtract(a[k], mask), d["K2"][k]["drop"])
            for code in GENRES:
                genre = reps[f"ref/{code}/syllable"]["real"][k]
                check_interval(np.divide(genre, a[k]), data["ratios"][f"{code}|{v}|unmasked|{k}"])
        assert d["rule4"]["best_polynesian_genre"] == "rap"
        check_interval(np.divide(reps["ref/fin_chant/syllable"]["real"]["rep2_excess"],
                                 reps["ref/rap/syllable"]["real"]["rep2_excess"]),
                       d["rule4"]["kalevala_vs_best_polynesian_rep2"])
        results[v] = {
            "chance": quantiles(np.divide(a["rep2"], a["rep2_excess"])),
            "K1": ratios[v], "decisions": decisions, "K5_texts": hits, "rule4": r4,
            "loo_ranges": {k: span(loo, k) for k in MEASURES},
            "AA": endpoints(t["rep1"]), "highest_polynesian_AA_median": top,
            "AA_minus_top": quantiles(np.subtract(a["rep1"], reps[f"ref/{top}/syllable"]["real"]["rep1"])),
            "drop_no_C": {k: quantiles(np.subtract(a[k], reps[f"tablets/{v}/no_C"]["real"][k]))
                          for k in MEASURES},
            # Descriptive additive contrast within each replicate, not a registered test.
            "above_chance_after_shuffle_minus_lost": {
                k: quantiles(composition_contrast(np.array(a[k]), np.array(b[k]))) for k in MEASURES},
        }
    return {"run": run_id, "ranges": spans, "versions": results,
            "K5_raw_rep1_bounds": [summary["ref/fin_chant/word"]["rep1_excess"]["hi"],
                                   summary["tablets/raw/unmasked"]["rep1_excess"]["lo"]]}


def endpoints(row):
    return [row["lo"], row["median"], row["hi"]]


def check_interval(values, row):
    assert len(values) == row["n"]
    if len(values):
        np.testing.assert_allclose(quantiles(values), endpoints(row), rtol=1e-12, atol=1e-14)


def stability():
    a, b = [json.loads((RESULTS / name / "repetition.json").read_text())["summary"]
            for name in ORIGINAL]
    changes = {}
    for key in a:
        group = ("loo" if "/loo_" in key else "word" if key.endswith("/word") else "main_syllable")
        for k in MEASURES:
            x, y = (s[key][k]["median"] for s in (a, b))
            changes[group] = max(changes.get(group, (-1,)), (abs(x - y), key, k, x, y))
    return changes


def run(seed2):
    ids = ORIGINAL + [seed2]
    runs = [audit(name, i) for i, name in enumerate(ids)]
    path = new_run("h4-review", {"inputs": ids, "seeds": [0, 1, 2]})
    save(path, "audit.json", {"interval_order": ["lo", "median", "hi"],
                              "max_median_change_0_to_1": stability(), "runs": runs})
    lines = ["# H4 independent replicate audit", "",
             (RESULTS / seed2 / "report.md").read_text().splitlines()[2], "",
             "Intervals are 95% bootstrap percentiles. K1 uses independent jobs paired by index.",
             "See the input reports for shuffles, random substitutions and control languages.",
             "Genre, modern translations, differing line units and small samples limit interpretation.", "",
             "| Seed | Version | Quechua / tablets | Kalevala / tablets | K5 | Kalevala / Rapa Nui |",
             "|---|---|---|---|---|---|"]
    for i, row in enumerate(runs):
        for v, r in row["versions"].items():
            sa, control, rule = [f"{m:.5f} [{lo:.5f}–{hi:.5f}]"
                                 for lo, m, hi in (*r["K1"].values(), r["rule4"])]
            hits = ", ".join(r["K5_texts"]) or "none"
            lines.append(f"| {i} | {v} | {sa} | {control} | {hits} | {rule} |")
    save(path, "report.md", "\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    print(run(sys.argv[1]))
