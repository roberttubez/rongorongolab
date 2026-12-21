"""rongolab command line.

    rongolab prepare            build data/processed/ (syllabified corpora, summaries)
    rongolab verify-data        check raw data checksums  (--write to record them)
    rongolab benchmark          validate the engines on synthetic ciphers
    rongolab structural         Test A on Rongorongo
    rongolab decipher           Test B on Rongorongo
    rongolab repetition         H4: excess repetition vs genre-matched texts and the calendar mask
    rongolab plain-rates        H5: is the tablets' plain repeat rate evidence for a language type?
    rongolab all                benchmark, then both tests, then the summary report
    rongolab report             combine the latest runs into results/SUMMARY.md
    rongolab recurrence         recurring glyph sequences (horizontal, vertical) vs null texts
    rongolab influence          H6: would South American loans be noticed, and doubled sequences
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter

from .paths import PROCESSED, RESULTS


def cmd_prepare(_args) -> None:
    from .corpus.languages import LANGUAGES, load_language
    from .corpus.rongorongo import VERSIONS, load_corpus

    PROCESSED.mkdir(parents=True, exist_ok=True)
    summary = {}
    for v in VERSIONS:
        c = load_corpus(v)
        toks = [t for l in c.unit_lines() for t in l]
        (PROCESSED / f"rongorongo_{v}.json").write_text(json.dumps(
            {"meta": c.meta, "lines": c.unit_lines()}))
        summary[f"rongorongo_{v}"] = {"tokens": len(toks), "types": len(set(toks))}
    for code in LANGUAGES:
        for unit in ("syllable", "phoneme"):
            c = load_language(code, unit)
            (PROCESSED / f"{code}_{unit}.json").write_text(json.dumps(
                {"meta": c.meta, "group": c.group, "lines": [[list(w) for w in l] for l in c.lines]},
                ensure_ascii=False))
        toks = [t for l in load_language(code).unit_lines() for t in l]
        summary[code] = {"group": LANGUAGES[code].group, "syllables": len(toks),
                         "types": len(set(toks)),
                         "top": [t for t, _ in Counter(toks).most_common(10)]}
    (PROCESSED / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    for k, v in summary.items():
        print(f"{k:20s} {v}")


def cmd_verify(args) -> None:
    from .results import verify_checksums, write_checksums

    if args.write:
        print(f"wrote {write_checksums()}")
        return
    problems = verify_checksums()
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("raw data OK")


def cmd_benchmark(args) -> None:
    from .experiments.benchmark import run_benchmark

    run = run_benchmark(engines=args.engines, seed=args.seed, quick=args.quick)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_structural(args) -> None:
    from .experiments.structural import run_structural

    run = run_structural(seed=args.seed)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_decipher(args) -> None:
    from .experiments.decipher import run_decipher

    run = run_decipher(seed=args.seed, n_sub=args.n_sub, n_iter=args.n_iter)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_repetition(args) -> None:
    from .experiments.repetition import run_repetition

    run = run_repetition(seed=args.seed, n_boot=args.n_boot, quick=args.quick)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_boundary(args) -> None:
    from .experiments.boundary import run_boundary, run_k5_margin

    if args.k5_margin:
        run = run_k5_margin(tuple(args.seeds), n_boot=args.n_boot)
    else:
        run = run_boundary(seeds=tuple(args.seeds), n_boot=args.n_boot, quick=args.quick)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_plain_rates(args) -> None:
    from .experiments import plain_rates

    run = plain_rates.run_plain_rates(seed=args.seed, partner=args.partner)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_report(_args) -> None:
    from .report import write_summary

    print(write_summary())


def cmd_recurrence(args) -> None:
    from .experiments.recurrence import run_recurrence

    run = run_recurrence(seed=args.seed, n_null=args.n_null)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_influence(args) -> None:
    if args.pairs:
        from .experiments.pairs import run_pairs

        run = run_pairs(seed=args.seed, n=10 if args.quick else 200)
        print(run)
        print(open(f"{run}/report.md").read())
        return
    from .experiments.influence import run_influence

    small = dict(n_ref=20, n_mix=2, n_cal=5, n_gate=3, n_tablets=5, n_shuffles=50) if args.quick else {}
    run = run_influence(seed=args.seed, **small)
    print(run)
    print(open(f"{run}/report.md").read())


def cmd_all(args) -> None:
    cmd_benchmark(args)
    cmd_structural(args)
    cmd_decipher(args)
    cmd_report(args)


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="rongolab", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare").set_defaults(fn=cmd_prepare)
    v = sub.add_parser("verify-data")
    v.add_argument("--write", action="store_true")
    v.set_defaults(fn=cmd_verify)
    for name, fn in [("benchmark", cmd_benchmark), ("structural", cmd_structural),
                     ("decipher", cmd_decipher), ("all", cmd_all)]:
        s = sub.add_parser(name)
        s.add_argument("--seed", type=int, default=0)
        s.add_argument("--engines", choices=["all", "structural", "decipher", "plain-rates"], default="all",
                       help="plain-rates is H5's gate and is not part of all")
        s.add_argument("--quick", action="store_true", help="small, fast run for smoke tests")
        s.add_argument("--n-sub", type=int, default=4)
        s.add_argument("--n-iter", type=int, default=30000)
        s.set_defaults(fn=fn)
    r = sub.add_parser("repetition")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--n-boot", type=int, default=1000)
    r.add_argument("--quick", action="store_true", help="small, fast run for smoke tests")
    r.set_defaults(fn=cmd_repetition)
    r = sub.add_parser("repetition-boundary",
                       help="H4b: H4 with the registered blank-line boundaries and fixed Quechua cleaning")
    r.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    r.add_argument("--n-boot", type=int, default=1000)
    r.add_argument("--quick", action="store_true", help="small, fast run for smoke tests")
    r.add_argument("--k5-margin", action="store_true",
                   help="post hoc check only: K5 in raw over many seeds")
    r.set_defaults(fn=cmd_boundary)
    r = sub.add_parser("plain-rates", help="H5: the tablets' plain repeat rate (rules must be committed)")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--with", dest="partner", metavar="RUN",
                   help="finished run of the other seed (0 or 1), for the final verdict")
    r.set_defaults(fn=cmd_plain_rates)
    sub.add_parser("report").set_defaults(fn=cmd_report)
    r = sub.add_parser("recurrence", help="recurring glyph sequences, horizontal and vertical")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--n-null", type=int, default=200)
    r.set_defaults(fn=cmd_recurrence)
    r = sub.add_parser("influence", help="H6: mixing test and doubled sequences")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--quick", action="store_true", help="small, fast run for smoke tests")
    r.add_argument("--pairs", action="store_true", help="post hoc check only: doubled pairs in every text")
    r.set_defaults(fn=cmd_influence)
    args = p.parse_args(argv)
    RESULTS.mkdir(exist_ok=True)
    args.fn(args)


if __name__ == "__main__":
    main()
