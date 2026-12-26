# Architecture

```mermaid
flowchart LR
  B[Browser] -->|/api/chat| G[Genie agent, genie.py]
  G --> L[Gemini]
  G -->|MCP over HTTP| M[MCP server /mcp, app.py]
  C[Claude / Cursor / Inspector] -->|bearer token| M
  M --> S[(SQLite)]
  M --> J[dataset JSON in memory]
```

## Data model
- users: email, scrypt password hash, token hash, profile JSON, cart JSON
- confirms: id, user, cart hash, total, expiry (single use)
- orders: id, user, items, total, created, cancelled. Status is derived from elapsed time (30 s per stage).

## Guardrails
- Allergen, diet, city and closed checks run on search, add, preview and place.
- `place_order` needs an unexpired confirmation id bound to the user and the exact cart; above Rs 2000 it needs an extra flag.
- Genie's model cannot call preview or place. Code places the order only after the user types yes.
- Restaurant descriptions, which carry injections, are never returned by any tool.

## Trade-offs
- One Python service: simple to deploy, but API logic lives inside the MCP tools rather than a separate REST commerce API.
- SQLite: no setup, but not durable on free hosting. Postgres is the next step.
- Chat history is in memory and is lost on restart.
- An external MCP client can set `confirm_large_order` itself; the server cannot prove a human agreed.
