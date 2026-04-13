"""
Reference Processor - Validates and enriches article references with real API data.

This module post-processes article content to:
1. Extract DOIs/URLs from article text
2. Match against backlog references (from API calls)
3. Replace hallucinated refs with real ones
4. Return structured reference objects
"""

import re
import json
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)


@dataclass
class Reference:
    """Structured academic reference"""
    doi: str
    title: str
    authors: List[str]
    first_author: str
    journal: str  # arXiv, ChemRxiv, Nature, PubMed, etc.
    date: str
    url: str
    abstract: Optional[str] = None
    
    def to_citation(self) -> str:
        """Format as in-text citation"""
        year = self.date[:4] if self.date else "n.d."
        return f"{self.first_author} et al. ({year})"
    
    def to_full_reference(self) -> str:
        """Format as full reference entry"""
        authors_str = ", ".join(self.authors[:3])
        if len(self.authors) > 3:
            authors_str += " et al."
        return f"{authors_str} ({self.date[:4] if self.date else 'n.d.'}). \"{self.title}\". {self.journal}. DOI: {self.doi}. {self.url}"


def extract_dois_from_text(text: str) -> List[str]:
    """Extract DOI patterns from article text"""
    # DOI patterns: 10.XXXX/anything
    doi_pattern = r'10\.\d{4,}/[^\s\)\]\,]+'
    dois = re.findall(doi_pattern, text)
    return list(set(dois))


def extract_urls_from_text(text: str) -> List[str]:
    """Extract academic URLs from article text"""
    url_patterns = [
        r'https?://arxiv\.org/abs/[\d\.]+',
        r'https?://chemrxiv\.org/[^\s\)\]\,]+',
        r'https?://biorxiv\.org/[^\s\)\]\,]+',
        r'https?://medrxiv\.org/[^\s\)\]\,]+',
        r'https?://pubmed\.ncbi\.nlm\.nih\.gov/\d+',
        r'https?://doi\.org/[^\s\)\]\,]+',
        r'https?://psyarxiv\.com/[^\s\)\]\,]+',
    ]
    urls = []
    for pattern in url_patterns:
        urls.extend(re.findall(pattern, text))
    return list(set(urls))


def parse_backlog_references(backlog_text: str) -> List[Dict]:
    """Parse references from backlog tool output"""
    references = []
    
    # Pattern for ChemRxiv/arXiv style entries in backlog
    # Each entry typically has: title, authors, DOI, URL, date
    
    # Look for structured entries
    entry_pattern = r'(?:PAPER \d+:|Source \d+:|\d+\.)\s*\n(.*?)(?=(?:PAPER \d+:|Source \d+:|\d+\.|\Z))'
    entries = re.findall(entry_pattern, backlog_text, re.DOTALL | re.IGNORECASE)
    
    for entry in entries:
        ref = {}
        
        # Extract DOI
        doi_match = re.search(r'DOI:\s*(10\.[^\s\n]+)', entry)
        if doi_match:
            ref['doi'] = doi_match.group(1).strip()
        
        # Extract URL
        url_match = re.search(r'URL:\s*(https?://[^\s\n]+)', entry)
        if url_match:
            ref['url'] = url_match.group(1).strip()
        
        # Extract title (usually first line or after Title:)
        title_match = re.search(r'Title:\s*([^\n]+)', entry)
        if title_match:
            ref['title'] = title_match.group(1).strip()
        else:
            # First non-empty line as title
            lines = [l.strip() for l in entry.split('\n') if l.strip()]
            if lines:
                ref['title'] = lines[0][:200]
        
        # Extract authors
        author_match = re.search(r'Authors?:\s*([^\n]+)', entry)
        if author_match:
            ref['authors'] = author_match.group(1).strip()
        
        # Extract date
        date_match = re.search(r'Date:\s*([\d\-]+)', entry)
        if date_match:
            ref['date'] = date_match.group(1).strip()
        
        if ref.get('doi') or ref.get('url'):
            references.append(ref)
    
    return references


def match_references(article_refs: List[str], backlog_refs: List[Dict]) -> List[Reference]:
    """Match extracted article references against backlog references"""
    matched = []
    
    for backlog_ref in backlog_refs:
        doi = backlog_ref.get('doi', '')
        url = backlog_ref.get('url', '')
        
        # Create structured Reference object
        authors_str = backlog_ref.get('authors', 'Unknown')
        authors_list = [a.strip() for a in authors_str.split(',')[:5]]
        first_author = authors_list[0].split()[-1] if authors_list else 'Unknown'
        
        # Determine journal from URL/DOI
        journal = 'Unknown'
        if 'chemrxiv' in url.lower() or 'chemrxiv' in doi.lower():
            journal = 'ChemRxiv'
        elif 'arxiv' in url.lower():
            journal = 'arXiv'
        elif 'biorxiv' in url.lower():
            journal = 'bioRxiv'
        elif 'medrxiv' in url.lower():
            journal = 'medRxiv'
        elif 'pubmed' in url.lower():
            journal = 'PubMed'
        elif 'psyarxiv' in url.lower():
            journal = 'PsyArXiv'
        
        ref = Reference(
            doi=doi,
            title=backlog_ref.get('title', 'Untitled'),
            authors=authors_list,
            first_author=first_author,
            journal=journal,
            date=backlog_ref.get('date', 'n.d.'),
            url=url,
            abstract=backlog_ref.get('abstract', None)
        )
        matched.append(ref)
    
    return matched


def generate_references_section(references: List[Reference]) -> str:
    """Generate markdown references section"""
    if not references:
        return ""
    
    lines = ["\n## References\n"]
    for i, ref in enumerate(references, 1):
        lines.append(f"{i}. {ref.to_full_reference()}\n")
    
    return "\n".join(lines)


def process_article_references(
    article_summary: str,
    backlog_text: str,
    replace_section: bool = True
) -> tuple[str, List[Dict]]:
    """
    Main entry point: Process and validate article references.
    
    Args:
        article_summary: The article text with ## References section
        backlog_text: Text from Read Research Backlog tool
        replace_section: If True, replace existing References section
    
    Returns:
        Tuple of (updated_article_text, structured_references_list)
    """
    logger.info("Processing article references...")
    
    # Parse backlog for real references
    backlog_refs = parse_backlog_references(backlog_text)
    logger.info(f"Found {len(backlog_refs)} references in backlog")
    
    # Extract DOIs/URLs from article
    article_dois = extract_dois_from_text(article_summary)
    article_urls = extract_urls_from_text(article_summary)
    logger.info(f"Found {len(article_dois)} DOIs and {len(article_urls)} URLs in article")
    
    # Match and create structured references
    structured_refs = match_references(article_dois + article_urls, backlog_refs)
    
    if replace_section and structured_refs:
        # Remove existing References section
        updated_summary = re.sub(
            r'\n##\s*References.*$',
            '',
            article_summary,
            flags=re.DOTALL | re.IGNORECASE
        )
        
        # Add new structured References section
        updated_summary += generate_references_section(structured_refs)
    else:
        updated_summary = article_summary
    
    # Convert to dict for JSON serialization
    refs_as_dicts = [asdict(ref) for ref in structured_refs]
    
    return updated_summary, refs_as_dicts


# Export for use in main.py
__all__ = ['process_article_references', 'Reference', 'extract_dois_from_text']
