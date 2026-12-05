import pytest

import ledger
from app import app as flask_app


@pytest.fixture(autouse=True)
def isolated_ledger(tmp_path, monkeypatch):
    # Keep test calculations out of the real data/transactions.csv
    monkeypatch.setattr(ledger, "DEFAULT_PATH", tmp_path / "transactions.csv")


@pytest.fixture
def client():
    return flask_app.test_client()


def test_add(client):
    r = client.get("/calc?a=2&b=3&op=add")
    assert r.status_code == 200
    assert r.get_json()["result"] == 5


def test_sub(client):
    # Expected to FAIL: intentional bug in sub (returns a + b)
    r = client.get("/calc?a=5&b=3&op=sub")
    assert r.status_code == 200
    assert r.get_json()["result"] == 2


def test_mul(client):
    r = client.get("/calc?a=4&b=3&op=mul")
    assert r.status_code == 200
    assert r.get_json()["result"] == 12


def test_div(client):
    r = client.get("/calc?a=6&b=3&op=div")
    assert r.status_code == 200
    assert r.get_json()["result"] == 2


def test_div_by_zero(client):
    # Expected to FAIL: intentional bug, div by zero returns 500 instead of 400
    r = client.get("/calc?a=1&b=0&op=div")
    assert r.status_code == 400
    assert "error" in r.get_json()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_status(client):
    r = client.get("/status")
    assert r.status_code == 200
    assert "version" in r.get_json()


def test_config_endpoint(client):
    r = client.get("/config")
    assert r.status_code == 200
    assert "interval_ms" in r.get_json()
