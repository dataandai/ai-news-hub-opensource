"""
PapersWithCode Tool for Coding Crew
Scrapes trending papers and implementations from paperswithcode.com
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict

def scrape_paperswithcode_trending(max_results: int = 5) -> List[Dict]:
    """
    Scrape trending papers from PapersWithCode
    
    Args:
        max_results: Maximum number of results to return
        
    Returns:
        List of dictionaries containing paper information
    """
    try:
        url = "https://paperswithcode.com/"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        print(f"🔍 Scraping PapersWithCode trending papers...")
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        papers = []
        
        # Find paper cards (structure may vary, this is a basic approach)
        paper_items = soup.find_all('div', class_='paper-card', limit=max_results)
        
        if not paper_items:
            # Fallback: try different selectors
            paper_items = soup.find_all('div', class_='row infinite-item', limit=max_results)
        
        for item in paper_items[:max_results]:
            try:
                title_elem = item.find('h1') or item.find('a', class_='paper-title')
                title = title_elem.get_text(strip=True) if title_elem else "Unknown"
                
                link_elem = item.find('a', href=True)
                link = f"https://paperswithcode.com{link_elem['href']}" if link_elem and link_elem['href'].startswith('/') else (link_elem['href'] if link_elem else "")
                
                # Try to find GitHub stars or implementation count
                stars_elem = item.find('span', class_='badge-secondary')
                stars = stars_elem.get_text(strip=True) if stars_elem else "N/A"
                
                papers.append({
                    'title': title,
                    'url': link,
                    'implementations': stars,
                    'source': 'PapersWithCode'
                })
            except Exception as e:
                print(f"⚠️ Error parsing paper item: {e}")
                continue
        
        print(f"✅ Found {len(papers)} trending papers on PapersWithCode")
        return papers
        
    except requests.exceptions.Timeout:
        print("❌ PapersWithCode timeout")
        return []
    except requests.exceptions.RequestException as e:
        print(f"❌ PapersWithCode error: {e}")
        return []
    except Exception as e:
        print(f"❌ PapersWithCode scraping failed: {e}")
        return []

def format_paperswithcode_result(papers: List[Dict]) -> str:
    """
    Format PapersWithCode results as a string
    
    Args:
        papers: List of paper dictionaries
        
    Returns:
        Formatted string
    """
    if not papers:
        return "No trending papers found on PapersWithCode."
    
    result = f"Found {len(papers)} trending papers on PapersWithCode:\n\n"
    for i, paper in enumerate(papers, 1):
        result += f"{i}. {paper['title']}\n"
        result += f"   Implementations: {paper['implementations']}\n"
        result += f"   URL: {paper['url']}\n\n"
    
    return result

# Test function
if __name__ == "__main__":
    print("Testing PapersWithCode Scraper")
    print("=" * 80)
    
    papers = scrape_paperswithcode_trending(max_results=3)
    print(format_paperswithcode_result(papers))
