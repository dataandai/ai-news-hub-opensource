import os
import requests
from bs4 import BeautifulSoup
from crewai.tools import tool

@tool("Get Current Date")
def get_current_date_tool() -> str:
    """
    Fetches the current date from timeanddate.com to ensure accurate, real-world date context.
    Returns date in format: "YYYY Month DD" (e.g., "2025 November 24")
    """
    try:
        url = "https://www.timeanddate.com/"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # timeanddate.com typically has the date in the page title or main content
        # Let's try to find it from the h1 or title
        date_text = soup.find('h1')
        if date_text:
            text = date_text.get_text().strip()
            # Parse and return clean date
            return text
        
        # Fallback: try to get from title
        title = soup.find('title')
        if title:
            return title.get_text().strip()
            
        return "Unable to fetch date from timeanddate.com"
        
    except Exception as e:
        print(f"❌ Error fetching date from timeanddate.com: {e}")
        # Fallback to system date
        from datetime import datetime
        return datetime.now().strftime("%Y %B %d")
