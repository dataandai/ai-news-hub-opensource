"""
OSF Preprint Search Tool (SocArXiv, PsyArXiv, EarthArXiv)
Searches OSF-hosted preprint servers
"""
import requests
from datetime import datetime, timedelta
from typing import List, Dict

def search_osf_preprints(query: str, provider: str, max_results: int = 10, days_back: int = 7) -> List[Dict]:
    """
    Search OSF preprints for a specific provider
    
    Args:
        query: Search query
        provider: Preprint provider ('socarxiv', 'psyarxiv', 'eartharxiv')
        max_results: Maximum number of results
        days_back: Days back to search
        
    Returns:
        List of articles
    """
    try:
        # OSF API endpoint
        url = "https://api.osf.io/v2/preprints/"
        
        params = {
            "filter[provider]": provider,
            "filter[title,description]": query,
            "page[size]": max_results,
            "sort": "-date_published"
        }
        
        print(f"🔍 Searching {provider} for: {query}")
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        if 'data' not in data or not data['data']:
            print(f"⚠️ No results found in {provider}")
            return []
        
        articles = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        for item in data['data']:
            attrs = item.get('attributes', {})
            
            # Check date
            published_date_str = attrs.get('date_published')
            if published_date_str:
                try:
                    published_dt = datetime.strptime(published_date_str[:10], "%Y-%m-%d")
                    if published_dt < cutoff_date:
                        continue
                except ValueError:
                    pass
            
            # Get DOI
            links = item.get('links', {})
            preprint_doi = links.get('doi', '')
            
            # Get authors (requires separate call in OSF usually, but we'll skip for speed or use metadata if available)
            # OSF API structure is complex for authors, often just returning links.
            # We'll use a placeholder or try to fetch if critical. 
            # For now, "See Link" is safer to avoid N+1 queries.
            
            articles.append({
                'doi': preprint_doi,
                'title': attrs.get('title', ''),
                'abstract': attrs.get('description', ''),
                'authors': 'See Link', # OSF requires extra calls for authors
                'date': published_date_str[:10] if published_date_str else 'n.d.',
                'category': provider,
                'url': links.get('html', '')
            })
            
            if len(articles) >= max_results:
                break
        
        print(f"✅ Found {len(articles)} matching preprints in {provider}")
        return articles
        
    except Exception as e:
        print(f"❌ {provider} search failed: {e}")
        return []

def search_socarxiv(query: str, max_results: int = 10, days_back: int = 7) -> List[Dict]:
    return search_osf_preprints(query, 'socarxiv', max_results, days_back)

def search_psyarxiv(query: str, max_results: int = 10, days_back: int = 7) -> List[Dict]:
    return search_osf_preprints(query, 'psyarxiv', max_results, days_back)

def search_eartharxiv(query: str, max_results: int = 10, days_back: int = 7) -> List[Dict]:
    return search_osf_preprints(query, 'eartharxiv', max_results, days_back)

if __name__ == "__main__":
    print("Testing OSF Search Tools")
    print("SocArXiv:")
    results = search_socarxiv("social media", max_results=2, days_back=365)
    for r in results: print(f"- {r['title']}")
    
    print("\nPsyArXiv:")
    results = search_psyarxiv("anxiety", max_results=2, days_back=365)
    for r in results: print(f"- {r['title']}")
