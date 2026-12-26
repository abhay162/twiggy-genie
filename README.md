# Twiggy Genie
Food ordering over MCP. Live: https://twiggy-genie-we1c.onrender.com

## Setup
`pip install -r requirements.txt`, set `GEMINI_API_KEY` (see `.env.example`), then `uvicorn genie:app --port 8000`.

## Test login and MCP token
Use "Sign up" in the web app (any email, 8+ character password). For MCP:

    curl -X POST https://twiggy-genie-we1c.onrender.com/api/eval/token -H "content-type: application/json" -d '{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}'

MCP endpoint: `/mcp` (Streamable HTTP), header `Authorization: Bearer <token>`.

## Feature status
- Done: sign up/log in, profile, search and ETA, carts, order simulator, 8 MCP tools, confirmation in code, allergen/diet guardrails, Genie chat with tool trace and live cart, eval script.
- Partial: profile cannot be edited after sign up; tool calls stream but reply text arrives whole; a budget typed in chat is left to the model (only the profile budget is flagged); only two unit tests.
- Not done: preference memory, pushed live tracking, bonus features.

## Limits
Free hosting sleeps when idle (first request is slow) and SQLite data is lost on restart. ETA uses straight-line distance at 20 km/h from the city centre unless coordinates are set.

## Evals
`python evals.py <base-url>`. Results are in `eval_results.md`.

## AI usage log
Claude (Anthropic) wrote the code and documents (26 Dec 2026). I ran it, tested it, set up GitHub and deployed it on Render.
