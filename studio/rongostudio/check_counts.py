"""Optional comparison with a local checkout. Never used by the experiment."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from rongostudio.corpus import ROOT, load_tablets


def main():
    sibling = Path(sys.argv[1]).resolve()
    program = """
import json
from rongolab.corpus.rongorongo import load_tablets, GAP
print(json.dumps({k:load_tablets(k) for k in ['raw','clean','simple']}).replace(json.dumps(GAP),'null'))
"""
    other = json.loads(subprocess.check_output([sys.executable, "-c", program], cwd=sibling))
    report = {}
    for v, tabs in load_tablets().items():
        diffs = []
        if set(tabs) != set(other[v]):
            raise ValueError("Tablet IDs differ")
        for k, lines in tabs.items():
            if set(lines) != set(other[v][k]):
                raise ValueError("Line IDs differ")
            for line, seq in lines.items():
                for i, (a, b) in enumerate(zip(seq, other[v][k][line], strict=True), 1):
                    if a != b:
                        diffs.append(dict(line=line, position=i, studio=a, sibling=b))
        report[v] = dict(positions=sum(len(seq) for t in tabs.values() for seq in t.values()),
                         differences=diffs)
    source = sibling / "rongolab/corpus/rongorongo.py"
    report["loaderSHA256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    print(json.dumps(report, indent=2))
    (ROOT / "results/loader-audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
