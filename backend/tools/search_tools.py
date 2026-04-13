from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from duckduckgo_search import DDGS


class SearchInput(BaseModel):
    """Input schema for SearchTool."""
    query: str = Field(..., description="The search query to look up on the web")


class SearchTool(BaseTool):
    name: str = "Search the web"
    description: str = (
        "Searches the web for information using DuckDuckGo. "
        "Useful for finding recent news, articles, and information about any topic."
    )
    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str) -> str:
        """
        Execute the search and return formatted results.
        
        Args:
            query: The search query string
        
        Returns:
            A string containing search results with titles and snippets
        """
        try:
            ddgs = DDGS()
            results = ddgs.text(query, max_results=5)
            
            if not results:
                return "No results found."
            
            formatted_results = []
            for idx, result in enumerate(results, 1):
                title = result.get('title', 'No title')
                snippet = result.get('body', 'No description')
                link = result.get('href', '')
                # Register reference for generic web search
                try:
                    from .reference_registry import log_reference
                    log_reference(source="search", url=link, title=title)
                except Exception:
                    pass
                formatted_results.append(f"{idx}. {title}\n   {snippet}\n   {link}\n")
            
            return "\n".join(formatted_results)
        except Exception as e:
            return f"Search error: {str(e)}"


# Create an instance to use in agents
search_tool = SearchTool()
