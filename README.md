# Calc PoC

A minimal Flask calculator with a live health dashboard, a React calculator page, and a CSV history with replay checks.

## Run on Vertex AI Workbench (terminal, `jupyter` user)

Run these in a terminal on the Workbench VM, from the project folder `/home/jupyter/calc-poc`.

1. **Open a terminal** in JupyterLab (File > New > Terminal).

2. **Go to the project folder:**

   ```
   cd /home/jupyter/calc-poc
   ```

3. **Make sure the `jupyter` user owns the files** (only needed if they were copied in as another user):

   ```
   sudo chown -R jupyter:jupyter /home/jupyter/calc-poc
   ```

4. **Install the dependencies** (flask, pytest, python-dotenv):

   ```
   pip install -r requirements.txt
   ```

5. **Create `.env`** once. Skip this step if `.env` already exists:

   ```
   cp .env.example .env
   ```

   Then open `.env` and fill in your values. Keep `GITHUB_REPO` as `owner/repo` (no URL), and `GCP_REGION` as a region such as `us-central1`.

6. **Check the config** without starting the server:

   ```
   python -c "import config; e, w = config.validate(); config.print_report(e, w)"
   ```

   Every line should show `OK` or `WARN`. Any `FAIL` must be fixed in `.env` before you continue.

7. **Run the tests:**

   ```
   pytest -q
   ```

   Two tests are expected to fail: `test_sub` and `test_div_by_zero`. They correspond to the known, documented defects in `calc.py`. All other tests should pass.

8. **Start the app:**

   ```
   python app.py
   ```

   The config report prints first, then the server starts on port `APP_PORT` (default 5000). Leave this terminal running.

9. **Check it from a second terminal** (File > New > Terminal):

   ```
   curl http://localhost:5000/health
   curl "http://localhost:5000/calc?a=6&b=3&op=div"
   ```

10. **Open the pages in a browser.** The server listens on `localhost` only, so use one of these:
    - **Workbench proxy (no tunnel needed):** replace the `/lab/tree/...` part of your Workbench URL with `/proxy/5000/`. For example:
      - Calculator: https://47c779fe6b4b91dc-dot-us-central1.notebooks.googleusercontent.com/proxy/5000/static/calculator.html
      - Dashboard: https://47c779fe6b4b91dc-dot-us-central1.notebooks.googleusercontent.com/proxy/5000/static/dashboard.html
      - Health check: https://47c779fe6b4b91dc-dot-us-central1.notebooks.googleusercontent.com/proxy/5000/health

      If the health check returns a 404 or a proxy error, the proxy is not enabled on your instance. Use the SSH tunnel below instead.
    - **SSH tunnel:** forward port 5000 from the Workbench VM to `localhost:5000` on your computer, then open:
      - Calculator: http://localhost:5000/static/calculator.html
      - Health dashboard: http://localhost:5000/static/dashboard.html

11. **Check the history against the current code:**

    ```
    python replay.py
    ```

    It re-runs the last 5 saved calculations and reports any changed results. It exits with 0 if they all match, and 1 if any differ.

12. **Stop the app:** go to the terminal running `python app.py` and press `Ctrl+C`.

The pages load React from unpkg, so the VM needs outbound internet access.

## Local setup (any machine)

1. `pip install -r requirements.txt`
2. `cp .env.example .env` and fill it in once.
3. `python app.py`
4. Open http://localhost:5000/static/dashboard.html (or `/static/calculator.html`).
5. `pytest -q`

## Config checks

Settings are read from `.env` and validated on every start.

- **Errors stop startup.** Bad values such as a non-numeric `APP_PORT` or an `ANTHROPIC_API_KEY` that does not start with `sk-ant-` abort the app with `Startup aborted: fix .env and retry.`
- **The report shows which key is wrong.** Each key prints as `OK`, `WARN`, or `FAIL`, with the reason for any problem. The API key is shown only as its last 4 characters.
- **Warnings do not stop startup.** Empty `ANTHROPIC_API_KEY`, `GCP_PROJECT_ID`, or `GITHUB_REPO` show as `WARN`, since later steps need them.

## Data

- `data/transactions.csv` keeps the last 5 successful calculations. It is created automatically and is excluded from git.
- `.env` holds your settings and secrets. It is excluded from git.
