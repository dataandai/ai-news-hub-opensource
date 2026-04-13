from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

class TechBlogSearchInput(BaseModel):
    """Input schema for TechBlogSearchTool."""
    days_back: int = Field(default=7, description="Number of days to look back for posts")

class TechBlogSearchTool(BaseTool):
    name: str = "Search tech company AI blogs"
    description: str = (
        "Searches major tech company AI blogs for recent posts and announcements. "
        "Includes OpenAI, Google AI, Meta AI, Microsoft Research, DeepMind, Anthropic, etc."
    )
    args_schema: Type[BaseModel] = TechBlogSearchInput

    def _run(self, days_back: int = 7) -> str:
        """
        Scrape recent posts from major AI lab blogs.
        """
        
        # List of major AI lab blogs to check
        blogs = [
            {
                "name": "OpenAI",
                "url": "https://openai.com/news/",
                "selector": "article"
            },
            {
                "name": "Google AI Blog",
                "url": "https://blog.research.google/",
                "selector": "article"
            },
            {
                "name": "Meta AI",
                "url": "https://ai.meta.com/blog/",
                "selector": "article"
            },
            {
                "name": "DeepMind",
                "url": "https://deepmind.google/discover/blog/",
                "selector": "article"
            },
            {
                "name": "Anthropic",
                "url": "https://www.anthropic.com/news",
                "selector": "article"
            }
        ]
        
        results = []
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        for blog in blogs:
            try:
                response = requests.get(blog["url"], headers=headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Try to find articles/posts
                articles = soup.find_all(['article', 'div'], class_=['post', 'article', 'entry'], limit=3)
                
                if not articles:
                    # Fallback: try to find any links that might be posts
                    articles = soup.find_all('a', limit=5)
                
                for article in articles[:2]:  # Take top 2 from each
                    try:
                        # Extract title
                        title_elem = article.find(['h1', 'h2', 'h3', 'a'])
                        title = title_elem.get_text().strip() if title_elem else "No title"
                        
                        # Extract link
                        link_elem = article.find('a') if article.name != 'a' else article
                        link = link_elem.get('href', '') if link_elem else ''
                        
                        # Make absolute URL
                        if link and not link.startswith('http'):
                            from urllib.parse import urljoin
                            link = urljoin(blog["url"], link)
                        
                        if title and link:
                            results.append(f"[{blog['name']}] {title}\n   {link}")
                    except:
                        continue
                        
            except Exception as e:
                results.append(f"[{blog['name']}] Error accessing blog: {str(e)}")
                continue
        
        if not results:
            return "No recent posts found from tech company blogs."
        
        return "\n\n".join(results)

# Create an instance
tech_blog_search_tool = TechBlogSearchTool()
