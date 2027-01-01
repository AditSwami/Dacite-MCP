# Agent guidelines — Dacite-MCP

Python MCP server that lets an AI app read Adit's goals and tasks and suggest new ones.
It is a thin client of the Dacite FastAPI backend: the backend owns data and business rules.
These rules are not optional. If a change can't follow them, stop and ask.

## How a call flows
```
AI app ──▶ tools.py ──▶ api.py ──▶ Core/APIClient.py (Core/Auth.py adds the token) ──▶ backend
```

| File | Does | Never |
|---|---|---|
| `<Feature>/tools.py` | Tool names, descriptions, input types, shaping the result. One `register(mcp, api)`. | Build URLs or send requests. |
| `<Feature>/api.py` | One `<Feature>API` class holding the client as `self._client`, one method per endpoint, returns the backend's JSON. May build query params (`Tasks/api.py`). | Word text for the AI, catch errors. |
| `Core/` | Shared code, flat: no nested folders. | Know about a feature. |
| `app.py` | Builds everything once in `create_server` and registers features. | Hold logic. |

**No service layer.** PR #2 had Routes/Service/Repo and PR #4 removed it because the services only
passed calls through. Add `service.py` only when a tool has real logic.
**Skip `api.py`** when there is no feature endpoint to wrap: `Health` takes the client in
`register(mcp, client)` and calls it directly.

## Where things go
Folders are Capitalized. No `__init__.py`.
```
app.py          entry point: create_server, stdio or HTTP
Core/
  APIClient.py  the only place that sends API requests
  Auth.py       signs the backend token for the current user
  Verifier.py   checks the WorkOS token on HTTP requests
  Config.py     settings
  Errors.py     error shape and error decorators
  Logger.py     error log
Goals/          tools.py, api.py
Health/         tools.py only
Inbox/          tools.py, api.py
Tasks/          tools.py, api.py
```

## Writing a tool
From `Goals/tools.py`:
```python
@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
@tool_errors
def list_goals() -> Any:
    """List the user's goals. Call this first to get the goal_id that suggest_task needs."""
    return {"goals": [{key: goal.get(key) for key in FIELDS} for goal in api.get_all()]}
```
- **Names:** `verb_noun` in snake_case (so far `list_`, `suggest_`, `update_`, `dismiss_`, `check_`). Say what it means for the user,
  not the endpoint: `dismiss_suggestion` calls `inbox/delete`, and `goal_id` is sent as `gid`.
- **Annotations:** `read_only_hint=True` for tools that only read, `destructive_hint=True` for ones that delete.
- **Inputs:** `Annotated[type, Field(description=..., limits)]`. Make it a module constant when more than one tool
  in the file uses it (`GoalId`, `Title`). An id's description says which tool gives it ("from list_goals").
- **Limits** match the backend (title 1-50). Dates are `AwareDatetime`, sent with `.isoformat()`.
- **Descriptions:** the docstring says what the tool does, then when to use it and which tools to call first.
  `Field(description=)` describes only that one value; guidance on using the tool goes in the docstring.
- **Results:** a dict, never a bare list: put lists under a named key (`{"goals": [...]}`).
  Return only the fields the AI needs, listed in `FIELDS`, because everything returned fills its context window.
  For a list that can grow, follow `list_completed_tasks`: a `limit` input, and a `total` (the full count, before the limit) in the result.
  Tools that create or change something return the backend's reply as is.
- **Safety:** the AI suggests, the user decides. No tool that accepts a suggestion, or creates, changes or
  completes a task. Ask Adit before writing code for any new tool that writes.

## Errors and logging
- **Every backend failure is an `APIError`** holding an `ErrorModel` (`code`, `message`, `status_code`, `details`).
  `raise_for_error` builds it from the response.
- `@tool_errors` turns it into a failed result with that JSON; `@resource_errors` into a protocol error.
  So no try/except in tools or api files.
- Pass backend codes and messages through unchanged. For a check the server makes itself, raise
  `APIError(ErrorModel(code=..., message=...))`, reusing a backend code where one fits (`validation_error`).
- The SDK logs unexpected exceptions to `logs/errors.log` as JSON lines; the AI gets only a generic message.
  An `APIError` is not logged.
- **Never `print()`:** over stdio, stdout carries the protocol. Use `get_logger()`; it records errors only.

## Backend, auth and config
- All requests go through `APIClient`: `get`, `post`, `put`, `delete`. Paths have no leading slash and match the
  backend's exact case (`goals/getall`, `inbox/getAll`). `private=False` only for endpoints without login.
- `Auth` signs a 5-minute RS256 token (`aud: "mcp"`) on every call with `mcp_private.pem`. Over stdio it is for
  `DACITE_UID`; over HTTP it is for the user in the request's WorkOS token, checked by `Verifier`. The backend
  lets MCP tokens use only some routes, so a new endpoint must be opened there with `allow(...)`. Tools never touch tokens.
- Settings are read once in `Core/Config.py` from the environment or `.env.development`:
  `BASE_URL` (default `http://127.0.0.1:8000`), `DACITE_UID`, `AUTHKIT_DOMAIN`, `MCP_URL` and
  `MCP_PRIVATE_KEY_FILE`.
  Add a new setting to `Config`; never call `os.getenv` elsewhere. Never print, log or commit a token.
- **Backend truth** is `../Dacite`, next to Adit's main checkout (not inside a worktree):
  - endpoints: `<Feature>/Routes/Routes.py`
  - limits: `Models.py` in Goals, Users, Tasks and Logs; `Model.py` in Inbox
  - error codes: `Core/Service/Exceptions/Exceptions.py`
- Read it, never edit it from here. If a tool needs a backend change, stop and tell Adit.

## Python style
- A short docstring atop every file saying what it is for.
- Type hints on every signature, `X | None`. Constants in UPPER_CASE, private members with a leading `_`.
- Double quotes. Absolute imports from the repo root (`from Core.Errors import ...`).
- Comments only for why, not what. Comments and descriptions use short, plain words.
- Keep what's unused out: add a client method or helper when something calls it.

## Adding a tool or feature
1. Confirm the endpoint, its body and its limits in the backend.
2. Add the method in `<Feature>/api.py`.
3. Add the tool inside `register` in `<Feature>/tools.py`.
4. Add it to the tool list in `README.md`.
5. Test it end to end (see Running and testing).

- **New feature:** before step 2, also make the folder with both files (class `<Feature>API`). In `app.py` add
  `import <Feature>.tools as <feature>_tools` and register it in `create_server`. It needs a `README.md` layout entry as well
  as the tool list entry.
- If the new tool should be called before or after another, update that tool's docstring too
  (`list_current_tasks` is named in `suggest_task`).
- Change `Core/` only for something any feature could use, such as a new `APIClient` option;
  nothing feature-specific goes there.

## Running and testing
Run from the repo root (tested with Python 3.14):
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npx @modelcontextprotocol/inspector .venv/bin/python app.py   # browser UI, stdio (UI itself not tested)
npx --yes @modelcontextprotocol/inspector --cli .venv/bin/python app.py --method tools/list
.venv/bin/python app.py --http                                # http://127.0.0.1:8001/mcp
```
- A new worktree has neither `.venv` nor `.env.development` (both ignored by Git): create the venv there, and
  ask Adit for the settings rather than copying or printing a token.
- Listing tools needs no backend or token; calling them needs the backend running, `mcp_private.pem` and `DACITE_UID`.
- HTTP mode requires a WorkOS login (`AUTHKIT_DOMAIN`). It listens on `127.0.0.1` until hosting is set up.
- **There are no automated tests, so test end to end:** call each changed tool through a real MCP client against
  the real backend, including its error cases (unknown id, bad input, backend down).
- Every tool that writes (today `suggest_task`, `update_suggestion`, `dismiss_suggestion`) runs only against a backend with a
  throwaway database, never Adit's real goals, tasks or inbox.

## How agents work here
- **Roles:** Opus plans, decides and reviews, and never writes code. Codex agents do all subagent work: writing code,
  searching, running tests and builds, filing issues. Keep Claude token use low.
- **MCP only:** never mix backend, UI and MCP work in one thread.
- One branch per feature or bug, from `main`. Test end to end, then open a PR.
  Adit reviews and merges; never merge or push to `main`.
- Every PR description lists each file touched with a few words on what changed, kept current on later pushes,
  plus how it was tested and what wasn't.
- **Simple bug:** fix it in its own PR labelled `bug`. **Complex bug or one needing Adit's decision:** open a GitHub
  issue with a suggested fix. **Feature ideas:** mention them, don't build them.
- Explain each step to Adit: what things are named and why, and the right terms, so Adit can write better prompts.
- Build for scale and redundancy, and keep features easy to add, without adding layers a tool doesn't need yet.
- Never present a guess as Adit's preference; ask. Update this file when a rule changes.
