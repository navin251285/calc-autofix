import sys

from flask import Flask, jsonify, request

import config

errors, warnings = config.validate()
config.print_report(errors, warnings)
if errors:
    print("Startup aborted: fix .env and retry.")
    sys.exit(1)

app = Flask(__name__)


@app.route("/calc")
def calc():
    try:
        a = float(request.args.get("a", ""))
        b = float(request.args.get("b", ""))
    except ValueError:
        return jsonify({"error": "a and b must be numbers"}), 400

    op = request.args.get("op", "")
    if op == "add":
        result = a + b
    elif op == "sub":
        result = a + b  # INTENTIONAL BUG: should be a - b. Do not fix.
    elif op == "mul":
        result = a * b
    elif op == "div":
        # INTENTIONAL BUG: no check for b == 0, so this raises and returns 500. Do not fix.
        result = a / b
    else:
        return jsonify({"error": f"unknown op: {op}"}), 400

    return jsonify({"result": result})


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/status")
def status():
    return jsonify({"status": "ok", "version": config.GIT_SHA}), 200


@app.route("/config")
def dashboard_config():
    return jsonify({"interval_ms": int(config.DASHBOARD_INTERVAL_MS)})


if __name__ == "__main__":
    app.run(port=int(config.APP_PORT))
