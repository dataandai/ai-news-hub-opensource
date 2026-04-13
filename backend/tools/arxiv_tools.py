"""
arXiv Search Tool - Fetches papers from arXiv API with structured metadata.

Returns: DOI, authors, title, abstract, categories, dates
"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import urllib.parse
import logging

logger = logging.getLogger(__name__)

# CrewAI Tool imports
try:
    from crewai.tools import BaseTool
    from pydantic import BaseModel, Field
    from typing import Type as TypingType
    
    class ArxivSearchInput(BaseModel):
        query: str = Field(..., description="Search query for arXiv papers")
    
    class ArxivSearchTool(BaseTool):
        name: str = "arXiv Research Search"
        description: str = "Search arXiv for recent AI/ML research papers. Returns title, authors, DOI, abstract, and URL."
        args_schema: TypingType[BaseModel] = ArxivSearchInput
        
        def _run(self, query: str) -> str:
            articles = search_arxiv(query, max_results=5, days_back=30)
            if not articles:
                return f"No arXiv papers found for: {query}"
            
            result = f"Found {len(articles)} arXiv papers:\n\n"
            for i, a in enumerate(articles, 1):
                result += f"{i}. {a['title']}\n"
                result += f"   Authors: {a['authors']}\n"
                result += f"   DOI: {a['doi']}\n"
                result += f"   Date: {a['date']}\n"
                result += f"   URL: {a['url']}\n"
                result += f"   Abstract: {a['abstract'][:200]}...\n\n"
                # Register reference for arXiv article
                try:
                    from .reference_registry import log_reference
                    log_reference(source="arxiv", url=a['url'], title=a['title'])
                except Exception:
                    pass
            return result
    
    # Export tool instance for agents
    arxiv_tool = ArxivSearchTool()
    
except ImportError:
    # Fallback if CrewAI not available
    arxiv_tool = None


def search_arxiv(
    query: str,
    max_results: int = 10,
    days_back: int = 30,
    categories: Optional[List[str]] = None
) -> List[Dict]:
    """
    Search arXiv for papers matching query.
    
    Args:
        query: Search query (title, abstract, author)
        max_results: Maximum number of results
        days_back: How many days back to search
        categories: Optional list of arXiv categories (e.g., ['cs.AI', 'cs.LG'])
    
    Returns:
        List of paper dictionaries with structured metadata
    """
    try:
        # Build query
        search_query = f"all:{query}"
        if categories:
            cat_query = " OR ".join([f"cat:{cat}" for cat in categories])
            search_query = f"({search_query}) AND ({cat_query})"
        
        # arXiv API endpoint
        base_url = "http://export.arxiv.org/api/query"
        params = {
            "search_query": search_query,
            "start": 0,
            "max_results": max_results * 2,  # Fetch extra for date filtering
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
        
        logger.info(f"🔍 Searching arXiv for: {query}")
        
        response = requests.get(base_url, params=params, timeout=15)
        response.raise_for_status()
        
        # Parse XML response
        root = ET.fromstring(response.content)
        ns = {'atom': 'http://www.w3.org/2005/Atom', 'arxiv': 'http://arxiv.org/schemas/atom'}
        
        articles = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        for entry in root.findall('atom:entry', ns):
            # Extract arxiv ID
            id_elem = entry.find('atom:id', ns)
            arxiv_id = id_elem.text.split('/')[-1] if id_elem is not None else ""
            
            # Extract title
            title_elem = entry.find('atom:title', ns)
            title = title_elem.text.strip().replace('\n', ' ') if title_elem is not None else ""
            
            # Extract abstract
            summary_elem = entry.find('atom:summary', ns)
            abstract = summary_elem.text.strip()[:500] if summary_elem is not None else ""
            
            # Extract authors
            authors = []
            for author in entry.findall('atom:author', ns):
                name_elem = author.find('atom:name', ns)
                if name_elem is not None:
                    authors.append(name_elem.text)
            
            # Extract published date
            published_elem = entry.find('atom:published', ns)
            published_date = ""
            if published_elem is not None:
                published_date = published_elem.text[:10]
                try:
                    pub_dt = datetime.strptime(published_date, "%Y-%m-%d")
                    if pub_dt < cutoff_date:
                        continue  # Skip old papers
                except ValueError:
                    pass
            
            # Extract categories
            categories_list = []
            for category in entry.findall('arxiv:primary_category', ns):
                cat_term = category.get('term', '')
                if cat_term:
                    categories_list.append(cat_term)
            for category in entry.findall('atom:category', ns):
                cat_term = category.get('term', '')
                if cat_term and cat_term not in categories_list:
                    categories_list.append(cat_term)
            
            # Get DOI if available
            doi = ""
            for link in entry.findall('atom:link', ns):
                if link.get('title') == 'doi':
                    doi = link.get('href', '').replace('http://dx.doi.org/', '')
            
            # If no DOI, use arXiv ID format
            if not doi:
                doi = f"arXiv:{arxiv_id}"
            
            articles.append({
                'arxiv_id': arxiv_id,
                'doi': doi,
                'title': title,
                'abstract': abstract,
                'authors': ", ".join(authors),
                'authors_list': authors,
                'date': published_date,
                'categories': categories_list,
                'url': f"https://arxiv.org/abs/{arxiv_id}",
                'pdf_url': f"https://arxiv.org/pdf/{arxiv_id}.pdf",
                'journal': 'arXiv'
            })
            
            if len(articles) >= max_results:
                break
        
        logger.info(f"✅ Found {len(articles)} papers from arXiv")
        return articles
        
    except Exception as e:
        logger.error(f"❌ arXiv search failed: {e}")
        return []


def format_arxiv_citation(article: Dict) -> str:
    """Format arXiv paper as citation string"""
    authors = article.get('authors', 'Unknown')
    first_author = authors.split(',')[0].strip() if authors else 'Unknown'
    # Get last name
    first_author_last = first_author.split()[-1] if first_author else 'Unknown'
    date = article.get('date', 'n.d.')
    arxiv_id = article.get('arxiv_id', '')
    return f"{first_author_last} et al. arXiv:{arxiv_id}, {date}"


def get_arxiv_by_id(arxiv_id: str) -> Optional[Dict]:
    """Fetch a specific arXiv paper by ID"""
    try:
        base_url = "http://export.arxiv.org/api/query"
        params = {"id_list": arxiv_id}
        
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        
        root = ET.fromstring(response.content)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        entry = root.find('atom:entry', ns)
        if entry is None:
            return None
        
        # Parse entry (same as search)
        title_elem = entry.find('atom:title', ns)
        title = title_elem.text.strip().replace('\n', ' ') if title_elem is not None else ""
        
        authors = []
        for author in entry.findall('atom:author', ns):
            name_elem = author.find('atom:name', ns)
            if name_elem is not None:
                authors.append(name_elem.text)
        
        return {
            'arxiv_id': arxiv_id,
            'doi': f"arXiv:{arxiv_id}",
            'title': title,
            'authors': ", ".join(authors),
            'url': f"https://arxiv.org/abs/{arxiv_id}",
            'journal': 'arXiv'
        }
    except Exception as e:
        logger.error(f"Failed to fetch arXiv paper {arxiv_id}: {e}")
        return None


if __name__ == "__main__":
    print("Testing arXiv Search Tool")
    papers = search_arxiv("machine learning drug discovery", max_results=3, days_back=30)
    for p in papers:
        print(f"- {p['title'][:60]}... ({p['date']}) - {p['doi']}")
