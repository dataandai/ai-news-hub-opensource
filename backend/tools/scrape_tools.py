from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
import requests
from bs4 import BeautifulSoup

class ScrapeWebsiteInput(BaseModel):
    """Input schema for ScrapeWebsiteTool."""
    url: str = Field(..., description="The URL of the website to scrape")

class ScrapeWebsiteTool(BaseTool):
    name: str = "Read website content"
    description: str = (
        "Reads the content of a specific website URL. "
        "Useful for getting the full text of an article to analyze it in detail."
    )
    args_schema: Type[BaseModel] = ScrapeWebsiteInput

    def _run(self, url: str) -> str:
        """
        Scrapes the website and returns the text content.
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Break into lines and remove leading/trailing space on each
            lines = (line.strip() for line in text.splitlines())
            # Break multi-headlines into a line each
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            # Drop blank lines
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            # Limit length to avoid token limits
            return text[:8000]
            
        except Exception as e:
            return f"Error reading website: {str(e)}"

# Create an instance
scrape_tool = ScrapeWebsiteTool()
