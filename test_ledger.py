import csv

import calc
import ledger
import replay


def test_keeps_only_last_five_rows(tmp_path):
    path = tmp_path / "transactions.csv"
    for i in range(7):
        ledger.append("add", i, 1, i + 1, path=path, timestamp=f"t{i}")
    rows = ledger.read(path)
    assert len(rows) == ledger.MAX_ROWS == 5
    assert [r["timestamp"] for r in rows] == ["t2", "t3", "t4", "t5", "t6"]


def test_replay_clean_history_has_no_mismatches(tmp_path):
    path = tmp_path / "transactions.csv"
    ledger.append("mul", 4, 3, calc.compute("mul", 4, 3), path=path)
    ledger.append("div", 6, 3, calc.compute("div", 6, 3), path=path)
    assert replay.replay(path) == []


def test_replay_detects_changed_output(tmp_path):
    path = tmp_path / "transactions.csv"
    ledger.append("mul", 4, 3, 99, path=path)  # recorded result that the code no longer produces
    mismatches = replay.replay(path)
    assert len(mismatches) == 1
    assert "recorded 99.0 now 12.0" in mismatches[0]


def test_ledger_file_is_plain_csv(tmp_path):
    path = tmp_path / "transactions.csv"
    ledger.append("add", 2, 3, 5, path=path)
    with path.open() as f:
        rows = list(csv.reader(f))
    assert rows[0] == ledger.FIELDS
    assert rows[1][1:] == ["add", "2.0", "3.0", "5.0"]
