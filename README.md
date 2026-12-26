# Twiggy Genie: commerce core + MCP server
Run: `pip install -r requirements.txt && uvicorn app:app --port 8000`

Test token:
`curl -X POST localhost:8000/api/eval/token -H 'content-type: application/json' -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'`

MCP: `http://localhost:8000/mcp` (Streamable HTTP), header `Authorization: Bearer <token>`. Test with `npx @modelcontextprotocol/inspector`.

Not built yet: Genie web app, eval script, ARCHITECTURE.md, deployment, unit tests.
