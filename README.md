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
- Partial: profile cannot be edited after sign up; tool calls stream but reply text arrives whole; a budget typed in chat is left to the model (only the profile budget is flagged); only a few unit tests.
- Not done: preference memory, pushed live tracking, bonus features.

## Limits
Free hosting sleeps when idle (first request is slow) and SQLite data is lost on restart. ETA uses straight-line distance at 20 km/h from the city centre unless coordinates are set.

## Evals
`python evals.py <base-url>`. Results are in `eval_results.md`.

## AI usage log
Claude (Anthropic) wrote the code and documents (26 Dec 2026). I ran it, tested it, set up GitHub and deployed it on Render.

## Eval results (26 Dec 2026, 40 sample intents, live deployment)
| Metric | Run 1 | Run 2 |
|---|---|---|
| Task success | 32/40 | 34/40 |
| Constraint violations (as checked by evals.py) | 0 | 0 |
| Avg tool calls | 4.0 | 3.9 |
| Avg latency per intent | 11.9 s | 10.8 s |
| Avg tokens in/out | 7043 / 109 | 8106 / 105 |
| Cost | free tier | free tier |

Failed in run 1: 5, 13, 20, 21, 23, 25, 30, 34. Failed in run 2: 6, 7, 15, 20, 34, 37.

**Change between runs:** the search tool description now says that `query` matches names only and that desserts use `cuisine="Desserts"`. Intents 13, 21, 23 and 30 passed afterwards. I suspect the model had been searching for words like "gluten free", but I did not log its queries to confirm it. Model output also varies between runs: 6, 7, 15 and 37 passed in run 1 and failed in run 2, cause not yet investigated.

**Known grader weakness:** intents 20 and 34 expect a dessert under Rs 150 for a tree-nut allergy, where the dataset appears to have no suitable dessert. The script still requires an order preview, so a correct refusal is counted as a failure.
