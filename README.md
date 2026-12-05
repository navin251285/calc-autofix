# Calc PoC

A minimal Flask calculator with a live health dashboard.

## Setup

1. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill it in once:

   ```
   cp .env.example .env
   ```

3. Start the app:

   ```
   python app.py
   ```

4. Open the dashboard:

   http://localhost:<APP_PORT>/static/dashboard.html

   With the default `APP_PORT=5000`, that is http://localhost:5000/static/dashboard.html

5. Run the tests:

   ```
   pytest -q
   ```

## Config checks

Settings are read from `.env` and validated on every start.

- **Errors stop startup.** Bad values such as a non-numeric `APP_PORT` or an `ANTHROPIC_API_KEY` that does not start with `sk-ant-` abort the app with `Startup aborted: fix .env and retry.`
- **The report shows which key is wrong.** Each key prints as `OK`, `WARN`, or `FAIL`, with the reason for any problem. The API key is shown only as its last 4 characters.
- **Warnings do not stop startup.** Empty `ANTHROPIC_API_KEY`, `GCP_PROJECT_ID`, or `GITHUB_REPO` show as `WARN`, since later steps need them.
