"""Replay the saved ledger through the current code and report any output change.

Exit code 0 = every saved result still reproduces. Exit code 1 = at least one changed.
"""
import sys

import calc
import ledger


def replay(path=None):
    """Return a list of mismatch descriptions. Empty list means all rows match."""
    mismatches = []
    for i, row in enumerate(ledger.read(path), start=1):
        op = row["op"]
        a, b = float(row["a"]), float(row["b"])
        recorded = float(row["result"])
        try:
            got = calc.compute(op, a, b)
        except Exception as exc:  # any failure on replay counts as a mismatch
            mismatches.append(f"row {i}: {op}({a}, {b}) recorded {recorded} now raises {type(exc).__name__}")
            continue
        if got != recorded:
            mismatches.append(f"row {i}: {op}({a}, {b}) recorded {recorded} now {got}")
    return mismatches


def main():
    rows = ledger.read()
    if not rows:
        print("replay: no history yet (data/transactions.csv is empty or missing)")
        return 0
    mismatches = replay()
    print(f"replay: {len(rows)} rows checked, {len(mismatches)} mismatches")
    for m in mismatches:
        print("  " + m)
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
