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
    Inbox/
      tools.py
      api.py
    Tasks/
      tools.py
      api.py

## Tools
`check_health`, `list_goals`, `list_current_tasks`, `list_completed_tasks`, `list_inbox`, `suggest_task`, `update_suggestion`, `dismiss_suggestion`.
There is no accept tool on purpose: only the user turns a suggestion into a task.

To add a feature, make a folder with `tools.py` and `api.py`, and register it in `app.py`.
Add a `service.py` only when a tool has real logic.

## Run
Put `BASE_URL` and `REFRESH_TOKEN` in `.env.development` (ignored by Git), start the backend, then:

    npx @modelcontextprotocol/inspector .venv/bin/python app.py

## Run over HTTP (this computer only)

    .venv/bin/python app.py --http
    claude mcp add --transport http dacite http://127.0.0.1:8001/mcp
