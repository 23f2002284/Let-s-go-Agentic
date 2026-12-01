# Challenge 5.17: GitHub Repo Summary Agent (Real API + MCP)

> Saved for later — complete after finishing the core modules!
> (Combines Phase 5.5's GitHub Agent Challenge from `MASTER_PLAN.md` with MCP!)

## Your Mission

1. Build a **GitHub Repo Agent** (in `09-real-tools/04-mcp-server/` or a new tool) that accepts a public GitHub repo URL (like `https://github.com/23f2002284/Let-s-go-Agentic`) and uses the **GitHub REST API** (no `git clone`!) to fetch:
   - `README.md`
   - Top 3 `.py` files
2. Handle `GITHUB_TOKEN` auth headers, `X-RateLimit-Remaining` checks, and `403`/`429` retry/error messages cleanly, then produce a crisp 1-page technical summary!
