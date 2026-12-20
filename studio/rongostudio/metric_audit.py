"""Cross-check the sibling implementation using separate scalar formulas."""
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

from rongostudio.corpus import ROOT, load_tablets, runs


def reference(rows):
    seq = [r for row in rows for r in runs(row)]
    counts = Counter(x for r in seq for x in r)
    n, k = sum(counts.values()), len(counts)

    def freq(size):
        return Counter(tuple(r[i:i+size]) for r in seq for i in range(len(r)-size+1))

    def repeated(size):
        c = freq(size)
        return 1 - sum(v == 1 for v in c.values()) / sum(c.values())

    def at_lag(lag):
        pairs = [(x,y) for r in seq for x,y in zip(r,r[lag:])]
        return sum(x == y for x,y in pairs) / len(pairs)

    h = -sum(v/n * math.log2(v/n) for v in counts.values()) + (k-1)/(2*n*math.log(2))
    pairs = freq(2)
    sources = Counter(x for r in seq for x in r[:-1])
    conditional = -sum(v*math.log2(v/sources[x]) for (x,_),v in pairs.items()) / sum(pairs.values())
    cutoff = min(100, k)
    x = [math.log(i+1) for i in range(cutoff)]
    y = [math.log(v) for _,v in counts.most_common(cutoff)]
    slope = sum((a-sum(x)/cutoff)*b for a,b in zip(x,y))/sum((a-sum(x)/cutoff)**2 for a in x)
    chance = sum(v**2 for v in counts.values()) / n**2
    return dict(h1=h, h_cond=conditional, redundancy=1-conditional/h, evenness=h/math.log2(k),
                log_types=math.log(k), hapax_frac=sum(v==1 for v in counts.values())/k,
                top10_cov=sum(v for _,v in counts.most_common(10))/n,
                top50_cov=sum(v for _,v in counts.most_common(50))/n, zipf_slope=slope,
                rep1=at_lag(1), rep2=at_lag(2), rep1_excess=at_lag(1)/chance,
                rep2_excess=at_lag(2)/chance, rep3gram=repeated(3), rep5gram=repeated(5))


def main():
    sibling = Path(sys.argv[1]).resolve()
    source = sibling / 'rongolab/stats.py'
    program = """
import json, sys
from rongolab.corpus import GAP
from rongolab.stats import features
print(json.dumps({k: features([[x or GAP for x in r] for r in rows])
                  for k, rows in json.load(sys.stdin).items()}))
"""
    rows = {v+'/'+k:list(lines.values()) for v,edition in load_tablets().items()
            for k,lines in edition.items()}
    other = json.loads(subprocess.check_output([sys.executable, '-c', program], cwd=sibling,
                                              input=json.dumps(rows).encode()))
    errors = Counter()
    for k, lines in rows.items():
        expected = reference(lines)
        if set(expected) != set(other[k]):
            raise ValueError("Metric names changed")
        for field, value in expected.items():
            actual = other[k][field]
            if not math.isfinite(actual):
                raise ValueError(f"Nonfinite score for {k} {field}")
            errors[field] = max(errors[field], abs(actual - value))
    out = dict(sourceSHA256=hashlib.sha256(source.read_bytes()).hexdigest(),
               input="Studio-normalized lines, supplied identically to both calculations",
               samples=len(rows), maxAbsError=errors, tolerance=1e-10,
               passed=max(errors.values()) < 1e-10)
    print(json.dumps(out, indent=2))
    (ROOT/'results/metric-audit.json').write_text(json.dumps(out, indent=2))
    if not out["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
