"""CSV ledger that keeps only the last MAX_ROWS calculations."""
import csv
import os
import threading
from pathlib import Path

FIELDS = ["timestamp", "op", "a", "b", "result"]
MAX_ROWS = 5
DEFAULT_PATH = Path(__file__).parent / "data" / "transactions.csv"

_lock = threading.Lock()


def _resolve(path):
    # Look up DEFAULT_PATH at call time so tests can redirect it.
    return Path(path) if path is not None else DEFAULT_PATH


def read(path=None):
    path = _resolve(path)
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def append(op, a, b, result, path=None, timestamp=None):
    """Add one row and keep only the newest MAX_ROWS. Writes atomically."""
    from datetime import datetime, timezone

    path = _resolve(path)
    row = {
        "timestamp": timestamp or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "op": op,
        "a": repr(float(a)),
        "b": repr(float(b)),
        "result": repr(float(result)),
    }
    with _lock:
        rows = read(path) + [row]
        rows = rows[-MAX_ROWS:]
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        with tmp.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(tmp, path)
    return row
