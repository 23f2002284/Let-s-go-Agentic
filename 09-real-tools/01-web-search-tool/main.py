# WHY THIS FILE EXISTS:
# Phase 5.5.1 — Production-Shaped Real Web Search Tool Wrapper.
# Wraps a live HTTP search API (Tavily if TAVILY_API_KEY is set, otherwise the
# live Wikipedia Search API via httpx) using strict input validation, timeouts,
# retry/rate-limit handling, and clean markdown formatting for an LLM agent.

from __future__ import annotations

import html
import os
import re
import time

import httpx
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

CHAT_MODEL = "gemini-2.5-flash"
WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
REQUEST_TIMEOUT_S = 8.0
MAX_QUERY_LEN = 300


def _strip_html(raw: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", raw)).strip()


def _search_wikipedia(query: str, max_results: int = 3) -> list[dict[str, str]]:
    """Call Wikipedia's live search API with timeout, User-Agent, and retry on 429/5xx."""
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": max_results,
    }
    headers = {"User-Agent": "AgenticConceptsLearner/1.0 (https://github.com/23f2002284/Let-s-go-Agentic)"}

    last_error: Exception | None = None
    for attempt in range(2):
        try:
            with httpx.Client(timeout=REQUEST_TIMEOUT_S, headers=headers) as client:
                resp = client.get(WIKIPEDIA_API_URL, params=params)
                if resp.status_code == 429 or resp.status_code >= 500:
                    time.sleep(0.5 * (attempt + 1))
                    continue
                resp.raise_for_status()
                payload = resp.json()
                hits = payload.get("query", {}).get("search", [])
                return [
                    {
                        "title": item["title"],
                        "snippet": _strip_html(item.get("snippet", "")),
                        "url": f"https://en.wikipedia.org/wiki/{item['title'].replace(' ', '_')}",
                    }
                    for item in hits
                ]
        except httpx.HTTPError as exc:
            last_error = exc
    raise RuntimeError(f"Search API request failed: {last_error}")


def _search_tavily(query: str, api_key: str, max_results: int = 3) -> list[dict[str, str]]:
    """Call Tavily's live web search endpoint when TAVILY_API_KEY is configured."""
    with httpx.Client(timeout=REQUEST_TIMEOUT_S) as client:
        resp = client.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "max_results": max_results},
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
        return [
            {
                "title": r.get("title", "Untitled"),
                "snippet": r.get("content", "")[:240],
                "url": r.get("url", ""),
            }
            for r in results
        ]


@tool
def search_web(query: str) -> str:
    """Search live external references and return top 3 results as formatted markdown.

    Use this tool when the user asks about technical standards, protocols, historical
    facts, or external topics that benefit from verified live lookup.

    Args:
        query: A concise, specific search query (1 to 300 characters).

    Returns:
        Markdown bullet list with title, URL, and snippet for top 3 matches.
    """
    cleaned = query.strip()
    if not cleaned or len(cleaned) > MAX_QUERY_LEN:
        raise ValueError(f"Query must be 1..{MAX_QUERY_LEN} characters.")

    tavily_key = os.getenv("TAVILY_API_KEY")
    if tavily_key:
        rows = _search_tavily(cleaned, tavily_key, max_results=3)
        backend = "Tavily"
    else:
        rows = _search_wikipedia(cleaned, max_results=3)
        backend = "Wikipedia Search API"

    if not rows:
        return f"No {backend} results found for '{cleaned}'."

    lines = [f"Results from {backend} for `{cleaned}`:"]
    for i, row in enumerate(rows, start=1):
        lines.append(f"{i}. **{row['title']}** ({row['url']})\n   {row['snippet']}")
    return "\n".join(lines)


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in environment or .env file.")

    print("=== Phase 5.5.1: Live Web Search Tool Wrapper ===")
    raw_results = search_web.invoke({"query": "Model Context Protocol"})
    print(raw_results)

    llm = ChatGoogleGenerativeAI(
        model=CHAT_MODEL,
        google_api_key=api_key,
        temperature=0,
    ).bind_tools([search_web])

    question = "Use search_web to look up 'HMAC' and explain what it stands for in 2 sentences with the URL."
    print(f"\nQ: {question}")
    ai_msg = llm.invoke(
        [
            SystemMessage(content="Always call search_web before answering factual lookups."),
            HumanMessage(content=question),
        ]
    )
    if ai_msg.tool_calls:
        call = ai_msg.tool_calls[0]
        tool_out = search_web.invoke(call["args"])
        print(f"Tool called: {call['name']}({call['args']})")
        final = llm.invoke(
            [
                HumanMessage(content=question),
                ai_msg,
                {"role": "tool", "content": tool_out, "tool_call_id": call["id"]},
            ]
        )
        print(f"A: {final.content}")
    else:
        print(f"A (no tool call): {ai_msg.content}")


if __name__ == "__main__":
    main()
