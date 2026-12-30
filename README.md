# Dacite-MCP

MCP server for Dacite (stdio).

## Layout

    app.py        builds everything and registers each feature
    Core/         shared: API client, auth, config, errors, logger
    Goals/
      tools.py    what the AI sees: names, descriptions, shaping
      api.py      backend calls
    Health/
      tools.py

To add a feature, make a folder with `tools.py` and `api.py`, and register it in `app.py`.
Add a `service.py` only when a tool has real logic.

## Run
Put `BASE_URL` and `REFRESH_TOKEN` in `.env.development` (ignored by Git), start the backend, then:

    npx @modelcontextprotocol/inspector .venv/bin/python app.py
