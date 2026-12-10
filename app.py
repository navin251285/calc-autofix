import sys

from flask import Flask, jsonify, request

import calc
import config
import ledger

errors, warnings = config.validate()
config.print_report(errors, warnings)
if errors:
    print("Startup aborted: fix .env and retry.")
    sys.exit(1)

app = Flask(__name__)


@app.route("/calc")
def run_calc():
    try:
        a = float(request.args.get("a", ""))
        b = float(request.args.get("b", ""))
    except ValueError:
        return jsonify({"error": "a and b must be numbers"}), 400

    op = request.args.get("op", "")
    try:
        # Division by zero is an intentional bug: it raises, so Flask returns 500.
        result = calc.compute(op, a, b)
    except calc.UnknownOp as exc:
        return jsonify({"error": str(exc)}), 400

    ledger.append(op, a, b, result)
    return jsonify({"result": result})


@app.route("/history")
def history():
    return jsonify({"transactions": ledger.read()["rows"]}), 200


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
