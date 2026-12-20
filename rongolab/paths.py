from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

RONGOPY = DATA_RAW / "rongopy"
UDHR = DATA_RAW / "udhr"
