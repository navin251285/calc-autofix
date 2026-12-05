"""Settings loaded from .env and validated at startup."""
import os

from dotenv import load_dotenv

load_dotenv()

# Raw string values. Parsing happens in validate().
APP_PORT = os.getenv("APP_PORT", "5000")
DASHBOARD_INTERVAL_MS = os.getenv("DASHBOARD_INTERVAL_MS", "1000")
GIT_SHA = os.getenv("GIT_SHA", "local-dev")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "")
GCP_REGION = os.getenv("GCP_REGION", "asia-south1")
CLOUD_RUN_SERVICE = os.getenv("CLOUD_RUN_SERVICE", "calc-poc")
GITHUB_REPO = os.getenv("GITHUB_REPO", "")

KEY_ORDER = [
    "APP_PORT",
    "DASHBOARD_INTERVAL_MS",
    "GIT_SHA",
    "ANTHROPIC_API_KEY",
    "GCP_PROJECT_ID",
    "GCP_REGION",
    "CLOUD_RUN_SERVICE",
    "GITHUB_REPO",
]


def validate():
    """Check the current module values. Returns (errors, warnings). Never exits."""
    errors = []
    warnings = []

    # APP_PORT: integer 1-65535
    try:
        port = int(APP_PORT)
        if not 1 <= port <= 65535:
            errors.append("APP_PORT: must be an integer from 1 to 65535")
    except ValueError:
        errors.append("APP_PORT: must be an integer from 1 to 65535")

    # DASHBOARD_INTERVAL_MS: integer, at least 500
    try:
        interval = int(DASHBOARD_INTERVAL_MS)
        if interval < 500:
            errors.append("DASHBOARD_INTERVAL_MS: must be at least 500")
    except ValueError:
        errors.append("DASHBOARD_INTERVAL_MS: must be an integer of at least 500")

    # ANTHROPIC_API_KEY: optional now, but if set it must look like an Anthropic key
    if ANTHROPIC_API_KEY:
        if not ANTHROPIC_API_KEY.startswith("sk-ant-"):
            # Show only the last 4 characters, never the full key
            masked = ANTHROPIC_API_KEY[-4:] if len(ANTHROPIC_API_KEY) > 4 else "****"
            errors.append(f"ANTHROPIC_API_KEY: must start with sk-ant- (ends with {masked})")
    else:
        warnings.append("ANTHROPIC_API_KEY: empty; auto-fix will not work until it is set")

    # GCP_PROJECT_ID: warning only
    if not GCP_PROJECT_ID:
        warnings.append("GCP_PROJECT_ID: empty; deployment steps need it")

    # GITHUB_REPO: if set, exactly owner/repo
    if GITHUB_REPO:
        parts = GITHUB_REPO.split("/")
        valid = len(parts) == 2 and all(parts) and not any(c.isspace() for c in GITHUB_REPO)
        if not valid:
            errors.append("GITHUB_REPO: must be exactly owner/repo (no spaces)")
    else:
        warnings.append("GITHUB_REPO: empty; later steps need it")

    return errors, warnings


def _status(key, errors, warnings):
    if any(e.startswith(key + ":") for e in errors):
        return "FAIL"
    if any(w.startswith(key + ":") for w in warnings):
        return "WARN"
    return "OK"


def _detail(key, errors, warnings):
    for msg in errors + warnings:
        if msg.startswith(key + ":"):
            return msg[len(key) + 1:].strip()
    return ""


def _display(key):
    value = globals()[key]
    if key == "ANTHROPIC_API_KEY":
        if not value:
            return "(empty)"
        return "****" + value[-4:] if len(value) > 4 else "****"
    return value if value else "(empty)"


def print_report(errors, warnings):
    """Print one line per key: status, key, value, and any message."""
    print("Config report:")
    for key in KEY_ORDER:
        status = _status(key, errors, warnings)
        detail = _detail(key, errors, warnings)
        line = f"  {status:<4}  {key:<22} {_display(key)}"
        if detail:
            line += f"  -> {detail}"
        print(line)
