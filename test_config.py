import pytest

import config


@pytest.fixture
def valid_config(monkeypatch):
    """Start every test from a known-good configuration."""
    monkeypatch.setattr(config, "APP_PORT", "5000")
    monkeypatch.setattr(config, "DASHBOARD_INTERVAL_MS", "1000")
    monkeypatch.setattr(config, "GIT_SHA", "test")
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    monkeypatch.setattr(config, "GCP_PROJECT_ID", "test-project")
    monkeypatch.setattr(config, "GCP_REGION", "asia-south1")
    monkeypatch.setattr(config, "CLOUD_RUN_SERVICE", "calc-poc")
    monkeypatch.setattr(config, "GITHUB_REPO", "owner/repo")
    return monkeypatch


def test_app_port_not_integer_is_error(valid_config):
    valid_config.setattr(config, "APP_PORT", "abc")
    errors, _ = config.validate()
    assert any(e.startswith("APP_PORT") for e in errors)


def test_app_port_out_of_range_is_error(valid_config):
    valid_config.setattr(config, "APP_PORT", "70000")
    errors, _ = config.validate()
    assert any(e.startswith("APP_PORT") for e in errors)


def test_valid_config_has_no_errors(valid_config):
    errors, _ = config.validate()
    assert errors == []


def test_bad_anthropic_key_is_error(valid_config):
    valid_config.setattr(config, "ANTHROPIC_API_KEY", "bad-key")
    errors, _ = config.validate()
    assert any(e.startswith("ANTHROPIC_API_KEY") for e in errors)


def test_empty_anthropic_key_is_warning_not_error(valid_config):
    valid_config.setattr(config, "ANTHROPIC_API_KEY", "")
    errors, warnings = config.validate()
    assert not any(e.startswith("ANTHROPIC_API_KEY") for e in errors)
    assert any(w.startswith("ANTHROPIC_API_KEY") for w in warnings)
