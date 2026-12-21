"""Standalone validation runner for the public studio snapshot."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import math
import platform
from collections import Counter

from rongostudio.corpus import ROOT, N, VERSIONS, PANELS, blocks, hashes, load_tablets, screen, runs
from rongostudio.experiments.validation import BOOT, DRAWS, FEATURES, SEEDS, compare, evaluate


def inventory(rows):
    seqs = [s for row in rows.values() for s in runs(row)]
    counts = Counter(x for seq in seqs for x in seq)
    total = sum(counts.values())
    return dict(tokens=total, types=len(counts), gaps=sum(r.count(None) for r in rows.values()),
                entropy=-sum(n / total * math.log2(n / total) for n in counts.values()),
                lines=len(rows))


def make_folds(tables):
    keep, omit = screen(tables)
    pool = {v: {k: blocks(row for l, row in d[k].items() if l not in omit[k]) for k in keep}
            for v, d in tables.items()}
    common = [k for k in keep if all(p[k] for p in pool.values())]
    return {v: {k: p[k] for k in common} for v, p in pool.items()}, omit


def classify(result):
    rows = list(result.values())
    signs = {r["delta"] > 0 for r in rows}
    reasons = []
    if len(signs) > 1:
        reasons.append("The direction changes across transcriptions.")
    if any(r["controlWins"] for r in rows):
        reasons.append("A control matches or beats the closest candidate.")
    if any(r["panelControlWins"] for r in rows):
        reasons.append("The control panel is at least as close as both candidate panels.")
    if any(not r["closerThanShuffle"] for r in rows):
        reasons.append("Shuffling can bring the leading panel just as close or closer.")
    if any(r["deltaCI"][0] <= 0 <= r["deltaCI"][1] for r in rows):
        reasons.append("At least one tablet interval includes zero.")
    if any(r["p"] * 9 > .05 for r in rows):
        reasons.append("The panel contrast does not consistently clear the order-shuffle test.")
    blend = all(r["blendCI"][0] > 0 and r["blendP"] * 9 <= .05 and not r["controlWins"]
                and r["scores"][3] < r["scores"][2] for r in rows)
    return dict(reasons=reasons, blend=blend,
                status="Inconclusive" if reasons else "Exploratory difference")


def markdown(data):
    rows = ["# Profile transfer • pending independent review", "",
            f"Seeds {data['seeds']}. Each tablet has equal weight. Δ is distance to South American "
            "minus distance to Polynesian references. Positive values favor the Polynesian panel. "
            "The 95% interval resamples tablets. P tests order against within-window shuffles. "
            "Compare to .05/9. Random symbol renaming leaves all scores unchanged.", "",
            "The modern UDHR translations share content. Related varieties, orthography, proxy "
            "syllables, short samples and the separate genre of Rapa Nui recitations limit transfer. "
            "No ancient-language inference or translation is supported.", ""]
    for u, bench in data["benchmark"].items():
        rows.extend([f"## {u.title()}", "",
                     f"Language accuracy {bench['exact']:.1%} vs {bench['chance']:.1%} chance. "
                     f"Balanced panel accuracy {bench['balanced']:.1%}. "
                     f"With the target language removed, balanced accuracy was {bench['unseen']:.1%} "
                     f"(95% language bootstrap {bench['unseenCI'][0]:.1%} to {bench['unseenCI'][1]:.1%}).", ""])
        if not bench["passed"]:
            rows.append("Failed the benchmark. Tablet scoring withheld.")
            continue
        verdict = data['verdict'][u]
        rows += [verdict["status"] + ". " + " ".join(verdict["reasons"]),
                 "Blend cleared all checks." if verdict["blend"] else "No reliable blend advantage.", "",
                 "|Edition|Windows|Δ|95% interval|Order p|Control wins|Blend gain|Blend p|",
                 "|---|---:|---:|---|---:|---|---:|---:|"]
        for v, r in data["results"][u].items():
            lo, hi = r["deltaCI"]
            rows.append(f"|{v}|{sum(r['windows'])}|{r['delta']:+.4f}|[{lo:+.4f}, {hi:+.4f}]|"
                        f"{r['p']:.4f}|{r['controlWins'] or r['panelControlWins']}|{r['blendGain']:+.4f}|{r['blendP']:.4f}|")
        rows.append("")
    return "\n".join(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["benchmark", "run"])
    ap.add_argument("--seeds", type=int, nargs=3, default=SEEDS)
    args = ap.parse_args()
    if len(set(args.seeds)) != 3 or min(args.seeds) < 0:
        ap.error("Specify three distinct nonnegative seeds")
    out = ROOT / "results" / ("profiles-" + "-".join(map(str, args.seeds)))
    out.mkdir(parents=True, exist_ok=True)
    sources = hashes()
    engines = {u: evaluate(u, args.seeds) for u in ("syllable", "letter", "word")}
    checks = {u: pair[0] for u, pair in engines.items()}
    (out / "benchmark.json").write_text(json.dumps(checks, indent=2, allow_nan=False))
    for u, b in checks.items():
        print(f"{u}   known language {b['exact']:.1%}   chance {b['chance']:.1%}   pass {b['passed']}")
    if args.command == "benchmark":
        return
    tables = load_tablets()
    folds, removed = make_folds(tables)
    results = {u: {v: compare(folds[v], b, models, args.seeds) for v in VERSIONS}
               for u, (b, models) in engines.items() if b["passed"]}
    inventory_data = {v: {k: inventory(d) for k, d in rows.items()} for v, rows in tables.items()}
    paths = sorted((ROOT / "rongostudio").rglob("*.py")) + [ROOT / "research/hypotheses/structure.md"]
    data = dict(seeds=args.seeds, draws=DRAWS, boot=BOOT, n=N, features=FEATURES, panels=PANELS,
                hashes=sources, code={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                      for p in paths}, python=platform.python_version(),
                packages={k: metadata.version(k) for k in ("numpy", "pykakasi")},
                inventory=inventory_data, removed=removed, benchmark=checks, results=results,
                verdict={u: classify(r) for u, r in results.items()})
    if hashes() != sources:
        raise ValueError("Source files changed during the run")
    (out / "report.json").write_text(json.dumps(data, indent=2, allow_nan=False))
    (out / "report.md").write_text(markdown(data))
    print(markdown(data))


if __name__ == "__main__":
    main()
