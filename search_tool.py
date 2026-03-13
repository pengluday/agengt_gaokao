import requests
from typing import List, Dict, Any
from config import config

TAVILY_API_URL = "https://api.tavily.com/search"


def web_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    api_key = config.get_tavily_api_key()
    if not api_key:
        return mock_search(query)

    payload = {
        "query": query,
        "max_results": max_results,
        "include_raw_content": False
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(TAVILY_API_URL, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        return data.get("results", [])
    except Exception as e:
        print(f"Search error: {e}")
        return mock_search(query)


def mock_search(query: str) -> List[Dict[str, Any]]:
    return [
        {
            "title": f"Search result for: {query}",
            "url": "https://example.com",
            "content": f"This is a mock search result for query: {query}. "
                       f"In production, this would be real search results from Tavily API."
        }
    ]


def format_search_results(results: List[Dict[str, Any]]) -> str:
    formatted = []
    for i, r in enumerate(results, 1):
        formatted.append(f"[{i}] {r.get('title', 'No title')}")
        formatted.append(f"    URL: {r.get('url', 'N/A')}")
        formatted.append(f"    {r.get('content', 'No content')[:500]}...")
        formatted.append("")
    return "\n".join(formatted)
