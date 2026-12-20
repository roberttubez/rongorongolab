from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

RONGOPY = DATA_RAW / "rongopy"
UDHR = DATA_RAW / "udhr"

# genre-matched reference texts (H4)
GREY = DATA_RAW / "grey1853"
EMERSON = DATA_RAW / "emerson1909"
KALEVALA = DATA_RAW / "kalevala"
ORE = DATA_RAW / "ore"
