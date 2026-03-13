import os
import re

from crewai.tools import tool
from firecrawl import FirecrawlApp


@tool
def web_search_tool(query: str):
    """
    Search the web and return cleaned markdown results.
    """
    app = FirecrawlApp(api_key=os.getenv("FIRECRAWL_API_KEY"))

    response = app.search(
        query=query,
        limit=5,
        scrape_options={"formats": ["markdown"]},
    )

    success = getattr(response, "success", None)
    data = getattr(response, "data", None)

    if success is False:
        return "Error using tool."

    if data is None and isinstance(response, dict):
        data = response.get("data", [])

    cleaned_chunks = []

    for result in data or []:
        if isinstance(result, dict):
            title = result.get("title", "")
            url = result.get("url", "")
            markdown = result.get("markdown", "")
        else:
            title = getattr(result, "title", "")
            url = getattr(result, "url", "")
            markdown = getattr(result, "markdown", "")

        cleaned = re.sub(r"\\+|\n+", " ", markdown).strip()
        cleaned = re.sub(r"\[[^\]]+\]\([^)]+\)|https?://[^\s]+", "", cleaned)

        cleaned_chunks.append({
            "title": title,
            "url": url,
            "markdown": cleaned,
        })

    return str(cleaned_chunks)