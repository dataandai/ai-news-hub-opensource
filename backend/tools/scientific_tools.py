from crewai.tools import BaseTool
from typing import Type, List, Dict
from pydantic import BaseModel, Field
from tools.pubmed_tools import search_pubmed, format_pubmed_citation
from tools.medrxiv_tools import search_medrxiv, format_medrxiv_citation
from tools.biorxiv_tools import search_biorxiv, format_biorxiv_citation
from tools.chemrxiv_tools import search_chemrxiv, format_chemrxiv_citation
from tools.osf_tools import search_socarxiv, search_psyarxiv

# --- Input Schemas ---

class ScientificSearchInput(BaseModel):
    """Input schema for scientific search tools."""
    query: str = Field(..., description="Search query for scientific papers")
    max_results: int = Field(default=5, description="Maximum number of results to return")
    days_back: int = Field(default=30, description="Filter papers published in the last N days")

# --- Tool Classes ---

class PubMedSearchTool(BaseTool):
    name: str = "PubMed Medical Literature Search"
    description: str = (
        "Search PubMed for peer-reviewed medical research. "
        "Returns titles, abstracts, authors, journal names, and PMIDs. "
        "Best for: finding review articles, clinical studies, meta-analyses."
    )
    args_schema: Type[BaseModel] = ScientificSearchInput

    def _run(self, query: str, max_results: int = 5, days_back: int = 30) -> str:
        articles = search_pubmed(query, max_results=max_results, review_only=True, days_back=days_back)
        if not articles:
            return f"No PubMed articles found for query: {query} in the last {days_back} days."
        
        result = f"Found {len(articles)} PubMed review articles (LAST {days_back} DAYS):\n\n"
        for i, article in enumerate(articles, 1):
            result += f"=== Article {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_pubmed_citation(article)}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
        return result

class BioRxivSearchTool(BaseTool):
    name: str = "bioRxiv Preprint Search"
    description: str = (
        "Search bioRxiv for recent biology preprints. "
        "Returns titles, abstracts, authors, DOIs, and publication dates. "
        "Best for: latest biology developments, emerging trends."
    )
    args_schema: Type[BaseModel] = ScientificSearchInput

    def _run(self, query: str, max_results: int = 5, days_back: int = 30) -> str:
        articles = search_biorxiv(query, max_results=max_results, days_back=days_back)
        if not articles:
            return f"No bioRxiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} bioRxiv preprints:\n\n"
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_biorxiv_citation(article)}\n"
            result += f"Category: {article['category']}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
        return result

class MedRxivSearchTool(BaseTool):
    name: str = "medRxiv Preprint Search"
    description: str = (
        "Search medRxiv for recent medical/health science preprints. "
        "Returns titles, abstracts, authors, DOIs, and publication dates. "
        "Best for: clinical trials, epidemiology, public health."
    )
    args_schema: Type[BaseModel] = ScientificSearchInput

    def _run(self, query: str, max_results: int = 5, days_back: int = 30) -> str:
        articles = search_medrxiv(query, max_results=max_results, days_back=days_back)
        if not articles:
            return f"No medRxiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} medRxiv preprints:\n\n"
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_medrxiv_citation(article)}\n"
            result += f"Category: {article['category']}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
        return result

class ChemRxivSearchTool(BaseTool):
    name: str = "ChemRxiv Preprint Search"
    description: str = (
        "Search ChemRxiv for recent chemistry preprints. "
        "Returns titles, abstracts, authors, DOIs. "
        "Best for: chemical research, materials science."
    )
    args_schema: Type[BaseModel] = ScientificSearchInput

    def _run(self, query: str, max_results: int = 5, days_back: int = 30) -> str:
        articles = search_chemrxiv(query, max_results=max_results, days_back=days_back)
        if not articles:
            return f"No ChemRxiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} ChemRxiv preprints:\n\n"
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_chemrxiv_citation(article)}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
        return result

class SocArxivSearchTool(BaseTool):
    name: str = "SocArXiv Preprint Search"
    description: str = (
        "Search SocArXiv for social science preprints. "
        "Returns titles, abstracts, and URLs. "
        "Best for: sociology, psychology, education, law."
    )
    args_schema: Type[BaseModel] = ScientificSearchInput

    def _run(self, query: str, max_results: int = 5, days_back: int = 30) -> str:
        articles = search_socarxiv(query, max_results=max_results, days_back=days_back)
        if not articles:
            return f"No SocArXiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} SocArXiv preprints:\n\n"
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
        return result

class PsyArxivSearchTool(BaseTool):
    name: str = "PsyArXiv Preprint Search"
    description: str = (
        "Search PsyArXiv for psychology preprints. "
        "Returns titles, abstracts, and URLs. "
        "Best for: psychology, behavioral science."
    )
    args_schema: Type[BaseModel] = ScientificSearchInput

    def _run(self, query: str, max_results: int = 5, days_back: int = 30) -> str:
        articles = search_psyarxiv(query, max_results=max_results, days_back=days_back)
        if not articles:
            return f"No PsyArXiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} PsyArXiv preprints:\n\n"
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
        return result

# --- Export Instances ---
pubmed_tool = PubMedSearchTool()
biorxiv_tool = BioRxivSearchTool()
medrxiv_tool = MedRxivSearchTool()
chemrxiv_tool = ChemRxivSearchTool()
socarxiv_tool = SocArxivSearchTool()
psyarxiv_tool = PsyArxivSearchTool()
