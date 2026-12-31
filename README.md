# Dacite-MCP

MCP server for Dacite (stdio).

## Layout

    app.py        builds everything and registers each feature
    Core/         shared: API client, auth, token check, config, errors, logger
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
The server signs its own 5-minute backend tokens. It needs `mcp_private.pem` in this folder, and the
backend needs the matching `mcp_public.pem`. `*.pem` files are ignored by Git. Make a pair with:

    openssl genrsa -out mcp_private.pem 2048
    openssl rsa -in mcp_private.pem -pubout -out mcp_public.pem

Put `BASE_URL` and `DACITE_UID` (your user id) in `.env.development` (ignored by Git), start the backend, then:

    npx @modelcontextprotocol/inspector .venv/bin/python app.py

## Run over HTTP (this computer only)

Set `AUTHKIT_DOMAIN` to your WorkOS AuthKit domain. In WorkOS, add `http://127.0.0.1:8001/mcp` as a
Resource Indicator (set `MCP_URL` if yours differs). Users sign in, and `DACITE_UID` is not used.

    .venv/bin/python app.py --http
    claude mcp add --transport http dacite http://127.0.0.1:8001/mcp
