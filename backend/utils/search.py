"""
AURA — Web Search Utility
"""

from typing import List, Dict

import httpx

from backend.config import SERPAPI_KEY


async def web_search(query: str) -> List[Dict]:
    """Perform web search using SerpAPI."""
    if not SERPAPI_KEY:
        return []

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://serpapi.com/search",
                params={
                    "q": query,
                    "api_key": SERPAPI_KEY,
                    "engine": "google",
                    "num": 3,
                },
            )
            data = response.json()
            results = []
            for result in data.get("organic_results", [])[:3]:
                results.append({
                    "title": result.get("title", ""),
                    "snippet": result.get("snippet", ""),
                    "link": result.get("link", ""),
                })
            return results
    except Exception:
        return []
