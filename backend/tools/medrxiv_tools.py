"""
medRxiv Search Tool for Medical AI Agent
Searches medRxiv preprint server for recent medical research
"""
import requests
from datetime import datetime, timedelta
from typing import List, Dict

def search_medrxiv(query: str, max_results: int = 10, days_back: int = 7) -> List[Dict]:
    """
    Search medRxiv for recent preprints matching query
    
    Args:
        query: Search query (e.g., "artificial intelligence")
        max_results: Maximum number of results to return (default: 10)
        days_back: How many days back to search (default: 7)
        
    Returns:
        List of dictionaries containing preprint information:
        - doi: DOI identifier
        - title: Article title
        - abstract: Article abstract
        - authors: Author string
        - date: Publication date
        - category: medRxiv category
        - url: medRxiv URL
    """
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # medRxiv API endpoint (same structure as bioRxiv but server='medrxiv')
        url = f"https://api.biorxiv.org/details/medrxiv/{start_date.strftime('%Y-%m-%d')}/{end_date.strftime('%Y-%m-%d')}"
        
        print(f"🔍 Searching medRxiv from {start_date.date()} to {end_date.date()}")
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if 'collection' not in data or not data['collection']:
            print("⚠️ No results found in medRxiv")
            return []
        
        articles = []
        query_lower = query.lower()
        
        for item in data['collection']:
            # Filter by query keywords in title or abstract
            title_lower = item.get('title', '').lower()
            abstract_lower = item.get('abstract', '').lower()
            
            if query_lower in title_lower or query_lower in abstract_lower:
                articles.append({
                    'doi': item.get('doi', ''),
                    'title': item.get('title', ''),
                    'abstract': item.get('abstract', ''),
                    'authors': item.get('authors', ''),
                    'date': item.get('date', ''),
                    'category': item.get('category', ''),
                    'url': f"https://www.medrxiv.org/content/{item.get('doi', '')}v1"
                })
                # Register reference for medRxiv article
                try:
                    from .reference_registry import log_reference
                    log_reference(source="medrxiv", url=f"https://www.medrxiv.org/content/{item.get('doi', '')}v1", title=item.get('title', ''))
                except Exception:
                    pass
                
                if len(articles) >= max_results:
                    break
        
        print(f"✅ Found {len(articles)} matching preprints in medRxiv")
        return articles
        
    except requests.exceptions.Timeout:
        print("❌ medRxiv API timeout")
        return []
    except requests.exceptions.RequestException as e:
        print(f"❌ medRxiv API error: {e}")
        return []
    except Exception as e:
        print(f"❌ medRxiv search failed: {e}")
        return []


def format_medrxiv_citation(article: Dict) -> str:
    """
    Format a medRxiv preprint as a citation string
    
    Args:
        article: Article dictionary from search_medrxiv()
        
    Returns:
        Formatted citation string
    """
    authors = article.get('authors', 'Unknown')
    # Get first author if multiple
    first_author = authors.split(';')[0].strip() if authors else 'Unknown'
    
    date = article.get('date', 'n.d.')
    doi = article.get('doi', '')
    
    return f"{first_author} et al. medRxiv, {date}. DOI: {doi}"


# Test function
if __name__ == "__main__":
    print("Testing medRxiv Search Tool")
    print("=" * 80)
    
    query = "artificial intelligence"
    articles = search_medrxiv(query, max_results=3, days_back=60)
    
    print(f"\nFound {len(articles)} preprints:\n")
    for i, article in enumerate(articles, 1):
        print(f"{i}. {article['title'][:100]}...")
        print(f"   {format_medrxiv_citation(article)}")
        print(f"   Category: {article['category']}")
        print(f"   URL: {article['url']}")
        print(f"   Abstract: {article['abstract'][:200]}...")
        print()
