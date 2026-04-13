"""
PubMed Search Tool - Fetches papers from NCBI PubMed/PMC API.

Returns: PMID, DOI, authors, title, journal, abstract
"""

import requests
from typing import List, Dict, Optional
import logging
import time

logger = logging.getLogger(__name__)

# NCBI E-utilities base URLs
ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


def search_pubmed(
    query: str,
    max_results: int = 10,
    days_back: int = 30
) -> List[Dict]:
    """
    Search PubMed for papers matching query.
    
    Args:
        query: Search query (title, abstract, MeSH terms)
        max_results: Maximum results to return
        days_back: Filter papers from last N days
    
    Returns:
        List of paper dictionaries with structured metadata
    """
    try:
        # Step 1: Search for PMIDs
        search_params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "json",
            "sort": "pub_date",
            "datetype": "pdat",
            "reldate": days_back
        }
        
        logger.info(f"🔍 Searching PubMed for: {query}")
        
        search_response = requests.get(ESEARCH_URL, params=search_params, timeout=15)
        search_response.raise_for_status()
        search_data = search_response.json()
        
        pmids = search_data.get('esearchresult', {}).get('idlist', [])
        
        if not pmids:
            logger.info("No results found in PubMed")
            return []
        
        # Rate limit for NCBI
        time.sleep(0.5)
        
        # Step 2: Fetch paper details
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
            "rettype": "abstract"
        }
        
        fetch_response = requests.get(EFETCH_URL, params=fetch_params, timeout=15)
        fetch_response.raise_for_status()
        
        # Parse XML response
        import xml.etree.ElementTree as ET
        root = ET.fromstring(fetch_response.content)
        
        articles = []
        
        for article in root.findall('.//PubmedArticle'):
            try:
                # PMID
                pmid_elem = article.find('.//PMID')
                pmid = pmid_elem.text if pmid_elem is not None else ""
                
                # Title
                title_elem = article.find('.//ArticleTitle')
                title = title_elem.text if title_elem is not None else ""
                
                # Abstract
                abstract_parts = []
                for abstract_text in article.findall('.//AbstractText'):
                    if abstract_text.text:
                        abstract_parts.append(abstract_text.text)
                abstract = " ".join(abstract_parts)[:500]
                
                # Authors
                authors = []
                for author in article.findall('.//Author'):
                    last_name = author.find('LastName')
                    first_name = author.find('ForeName')
                    if last_name is not None:
                        name = last_name.text
                        if first_name is not None:
                            name = f"{first_name.text} {last_name.text}"
                        authors.append(name)
                
                # Journal
                journal_elem = article.find('.//Journal/Title')
                journal = journal_elem.text if journal_elem is not None else "PubMed"
                
                # Publication Date
                pub_date = ""
                year_elem = article.find('.//PubDate/Year')
                month_elem = article.find('.//PubDate/Month')
                if year_elem is not None:
                    pub_date = year_elem.text
                    if month_elem is not None:
                        pub_date = f"{year_elem.text}-{month_elem.text}"
                
                # DOI
                doi = ""
                for article_id in article.findall('.//ArticleId'):
                    if article_id.get('IdType') == 'doi':
                        doi = article_id.text
                        break
                
                articles.append({
                    'pmid': pmid,
                    'doi': doi if doi else f"PMID:{pmid}",
                    'title': title,
                    'abstract': abstract,
                    'authors': ", ".join(authors),
                    'authors_list': authors,
                    'date': pub_date,
                    'journal': journal,
                    'url': f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                })
                # Register reference for PubMed article
                try:
                    from .reference_registry import log_reference
                    log_reference(source="pubmed", url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/", title=title)
                except Exception:
                    pass
                
            except Exception as e:
                logger.warning(f"Failed to parse PubMed article: {e}")
                continue
        
        logger.info(f"✅ Found {len(articles)} papers from PubMed")
        return articles
        
    except Exception as e:
        logger.error(f"❌ PubMed search failed: {e}")
        return []


def format_pubmed_citation(article: Dict) -> str:
    """Format PubMed paper as citation"""
    authors = article.get('authors', 'Unknown')
    first_author = authors.split(',')[0].strip() if authors else 'Unknown'
    first_author_last = first_author.split()[-1] if first_author else 'Unknown'
    date = article.get('date', 'n.d.')
    journal = article.get('journal', 'PubMed')
    doi = article.get('doi', '')
    return f"{first_author_last} et al. {journal}, {date}. {doi}"


if __name__ == "__main__":
    print("Testing PubMed Search Tool")
    papers = search_pubmed("machine learning drug discovery", max_results=3, days_back=90)
    for p in papers:
        print(f"- {p['title'][:60]}... ({p['date']}) - {p['doi']}")
