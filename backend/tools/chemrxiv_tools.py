"""
ChemRxiv Search Tool for Science Crew
Searches ChemRxiv preprint server for recent chemistry research
"""
import requests
from datetime import datetime, timedelta
from typing import List, Dict
import urllib.parse

def search_chemrxiv(query: str, max_results: int = 10, days_back: int = 7) -> List[Dict]:
    """
    Search ChemRxiv for recent preprints matching query
    
    Args:
        query: Search query
        max_results: Maximum number of results to return (default: 10)
        days_back: How many days back to search (default: 7)
        
    Returns:
        List of dictionaries containing preprint information
    """
    try:
        # ChemRxiv Public API endpoint
        url = "https://chemrxiv.org/engage/chemrxiv/public-api/v1/items"
        
        params = {
            "term": query,
            "limit": max_results,
            "sort": "PUBLISHED_DATE_DESC"  # Fixed: Use correct enum value
        }
        
        print(f"🔍 Searching ChemRxiv for: {query}")
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        if 'itemHits' not in data or not data['itemHits']:
            print("⚠️ No results found in ChemRxiv")
            return []
        
        articles = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        for hit in data['itemHits']:
            item = hit.get('item', {})
            
            # Check date
            published_date_str = item.get('publishedDate')
            if published_date_str:
                # Format: 2023-10-27T14:30:00.000Z
                try:
                    published_dt = datetime.strptime(published_date_str[:10], "%Y-%m-%d")
                    if published_dt < cutoff_date:
                        continue
                except ValueError:
                    pass
            
            # Get authors
            authors_list = item.get('authors', [])
            authors_str = ", ".join([f"{a.get('firstName', '')} {a.get('lastName', '')}" for a in authors_list])
            
            articles.append({
                'doi': item.get('doi', ''),
                'title': item.get('title', ''),
                'abstract': item.get('abstract', ''),
                'authors': authors_str,
                'date': published_date_str[:10] if published_date_str else 'n.d.',
                'category': 'Chemistry', # ChemRxiv doesn't have simple categories in the list view usually
                'url': f"https://chemrxiv.org/engage/chemrxiv/article-details/{item.get('id', '')}"
            })
            
            if len(articles) >= max_results:
                break
        
        print(f"✅ Found {len(articles)} matching preprints in ChemRxiv")
        return articles
        
    except Exception as e:
        print(f"❌ ChemRxiv search failed: {e}")
        return []

def format_chemrxiv_citation(article: Dict) -> str:
    """Format citation for ChemRxiv"""
    authors = article.get('authors', 'Unknown')
    first_author = authors.split(',')[0].strip() if authors else 'Unknown'
    date = article.get('date', 'n.d.')
    doi = article.get('doi', '')
    return f"{first_author} et al. ChemRxiv, {date}. DOI: {doi}"

if __name__ == "__main__":
    print("Testing ChemRxiv Search Tool")
    articles = search_chemrxiv("machine learning", max_results=3, days_back=365)
    for a in articles:
        print(f"- {a['title']} ({a['date']})")
