from duckduckgo_search import DDGS


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search DuckDuckGo for the given query.
    Returns a list of dicts: [{title, url, snippet}]
    Returns [] on any failure (rate limit, network error, etc.)
    """
    try:
        results = []
        with DDGS() as ddgs:
            raw = ddgs.text(query, max_results=max_results)
            for item in raw:
                results.append({
                    "title": item.get("title", "No Title"),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", ""),
                })
        return results
    except Exception:
        return []


def format_search_results(search_results: list[dict]) -> str:
    """
    Format collected search result blocks into a readable context string
    for LLM prompts.
    search_results = [{"query": str, "results": [{title, url, snippet}]}]
    """
    lines = []
    for block in search_results:
        query = block.get("query", "")
        lines.append(f"\n### Research Query: {query}")
        for i, r in enumerate(block.get("results", []), 1):
            lines.append(f"\n[Source {i}] {r['title']}")
            lines.append(f"URL: {r['url']}")
            lines.append(f"Excerpt: {r['snippet']}")
    return "\n".join(lines)


def extract_all_sources(search_results: list[dict]) -> list[dict]:
    """
    Flatten all search results into a deduplicated list of sources.
    Returns [{title, url}]
    """
    seen_urls = set()
    sources = []
    for block in search_results:
        for r in block.get("results", []):
            url = r.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                sources.append({"title": r.get("title", ""), "url": url})
    return sources
