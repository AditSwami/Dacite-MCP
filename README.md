# Dacite-MCP

MCP server for Dacite (stdio).

## Layout
Each feature has the same three layers as the FastAPI backend:
`Routes` (what the AI sees) → `Service` (logic) → `Repo` (backend calls).
Shared code is in `Core/`. `app.py` wires it together.

To add a feature, copy the `Goals/` folder's shape and register it in `app.py`.

## Run
Put `BASE_URL` and `REFRESH_TOKEN` in `.env.development` (ignored by Git), start the backend, then:

    npx @modelcontextprotocol/inspector .venv/bin/python app.py
