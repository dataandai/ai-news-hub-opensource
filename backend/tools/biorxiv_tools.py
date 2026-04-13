"""
bioRxiv/medRxiv Search Tool - Fetches preprints from bioRxiv API.

Returns: DOI, authors, title, abstract, dates
"""

import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


def search_biorxiv(
    query: str,
    max_results: int = 10,
    days_back: int = 30,
    server: str = "biorxiv"  # or "medrxiv"
) -> List[Dict]:
    """
    Search bioRxiv/medRxiv for preprints.
    
    Args:
        query: Search query
        max_results: Maximum results
        days_back: Days to look back
        server: "biorxiv" or "medrxiv"
    
    Returns:
        List of paper dictionaries
    """
    try:
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        # bioRxiv API - content endpoint
        # https://api.biorxiv.org/details/[server]/[interval]/[cursor]
        url = f"https://api.biorxiv.org/details/{server}/{start_date.strftime('%Y-%m-%d')}/{end_date.strftime('%Y-%m-%d')}"
        
        logger.info(f"🔍 Searching {server} for: {query}")
        
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        articles = []
        
        # Filter by query terms
        query_terms = query.lower().split()
        
        for item in data.get('collection', []):
            # Check if query matches title or abstract
            title = item.get('title', '').lower()
            abstract = item.get('abstract', '').lower()
            
            matches = sum(1 for term in query_terms if term in title or term in abstract)
            if matches < len(query_terms) * 0.5:  # At least 50% of terms match
                continue
            
            # Extract authors
            authors_str = item.get('authors', '')
            
            articles.append({
                'doi': item.get('doi', ''),
                'title': item.get('title', ''),
                'abstract': item.get('abstract', '')[:500],
                'authors': authors_str,
                'authors_list': [a.strip() for a in authors_str.split(';')[:5]],
                'date': item.get('date', ''),
                'category': item.get('category', ''),
                'url': f"https://www.{server}.org/content/{item.get('doi', '')}",
                'journal': server.capitalize()
            })
            # Register reference for bioRxiv/medRxiv article
            try:
                from .reference_registry import log_reference
                source_type = "medrxiv" if server == "medrxiv" else "biorxiv"
                log_reference(source=source_type, url=f"https://www.{server}.org/content/{item.get('doi', '')}", title=item.get('title', ''))
            except Exception:
                pass
            
            if len(articles) >= max_results:
                break
        
        logger.info(f"✅ Found {len(articles)} papers from {server}")
        return articles
        
    except Exception as e:
        logger.error(f"❌ {server} search failed: {e}")
        return []


def format_biorxiv_citation(article: Dict) -> str:
    """Format bioRxiv/medRxiv paper as citation"""
    authors = article.get('authors', 'Unknown')
    first_author = authors.split(';')[0].strip() if authors else 'Unknown'
    first_author_last = first_author.split()[-1] if first_author else 'Unknown'
    date = article.get('date', 'n.d.')
    journal = article.get('journal', 'bioRxiv')
    doi = article.get('doi', '')
    return f"{first_author_last} et al. {journal}, {date}. DOI: {doi}"


def search_medrxiv(query: str, max_results: int = 10, days_back: int = 30) -> List[Dict]:
    """Convenience function to search medRxiv"""
    return search_biorxiv(query, max_results, days_back, server="medrxiv")


if __name__ == "__main__":
    print("Testing bioRxiv Search Tool")
    papers = search_biorxiv("machine learning genomics", max_results=3, days_back=60)
    for p in papers:
        print(f"- {p['title'][:60]}... ({p['date']}) - DOI: {p['doi']}")
