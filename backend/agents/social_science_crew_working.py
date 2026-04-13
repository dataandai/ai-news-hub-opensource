import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.osf_tools import search_socarxiv, search_psyarxiv
from tools.pubmed_tools import search_pubmed
from crewai.tools import BaseTool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from tools.backlog_tool import backlog_tool
from model_config import get_model_config

llm = get_model_config("social_science")

class SocArXivSearchTool(BaseTool):
    """Search SocArXiv with SIMPLE keywords (1-2 words max, date is critical)"""
    name: str = "SocArXiv Preprint Search"
    description: str = "Search SocArXiv for recent sociology preprints. Use SIMPLE keywords only (1-2 words). Date verification is critical."
    
    def _run(self, query: str) -> str:
        # Simplify query to 1-2 keywords
        words = query.split()[:2]
        simple_query = " ".join(words)
        
        articles = search_socarxiv(simple_query, max_results=5, days_back=30)
        if not articles: 
            return f"No SocArXiv preprints found for: {simple_query}"
        result = f"Found {len(articles)} SocArXiv preprints for '{simple_query}':\n\n"
        for i, a in enumerate(articles, 1):
            result += f"{i}. {a['title']}\n   Date: {a['date']}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class PsyArXivSearchTool(BaseTool):
    """Search PsyArXiv with SIMPLE keywords (1-2 words max, date is critical)"""
    name: str = "PsyArXiv Preprint Search"
    description: str = "Search PsyArXiv for recent psychology preprints. Use SIMPLE keywords only (1-2 words). Date verification is critical."
    
    def _run(self, query: str) -> str:
        # Simplify query to 1-2 keywords
        words = query.split()[:2]
        simple_query = " ".join(words)
        
        articles = search_psyarxiv(simple_query, max_results=5, days_back=30)
        if not articles: 
            return f"No PsyArXiv preprints found for: {simple_query}"
        result = f"Found {len(articles)} PsyArXiv preprints for '{simple_query}':\n\n"
        for i, a in enumerate(articles, 1):
            result += f"{i}. {a['title']}\n   Date: {a['date']}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class PubMedSearchTool(BaseTool):
    """Search PubMed with complex keywords allowed (behavioral, psychological, social)"""
    name: str = "PubMed Research Search"
    description: str = "Search PubMed for psychology/social research. Complex search terms allowed (e.g., 'artificial intelligence mental health treatment')."
    
    def _run(self, query: str) -> str:
        articles = search_pubmed(query, max_results=5, review_only=False, days_back=90)
        if not articles: 
            return f"No PubMed articles found for: {query}"
        result = f"Found {len(articles)} PubMed articles:\n\n"
        for i, a in enumerate(articles, 1):
            authors = ", ".join(a.get('authors', [])[:3])
            if len(a.get('authors', [])) > 3:
                authors += " et al."
            pub_date = a.get('pub_date', {})
            date_str = f"{pub_date.get('Year', '')}-{pub_date.get('Month', '')}"
            result += f"{i}. {a['title']}\n   Authors: {authors}\n   Date: {date_str}\n   Journal: {a.get('journal', 'N/A')}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class SocialScienceCrew:
    def __init__(self):
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = "2025"

    def run(self):
        # Get Editor's Instruction
        editor_instruction = get_assignment("social_science")
        if not editor_instruction:
            editor_instruction = "Recent research on AI's impact on society, psychology, or human behavior"

        researcher = Agent(
            role='Social Science Research Specialist',
            goal='Find and synthesize recent social science papers on AI-related topics',
            backstory=f"""You are a dual specialist in psychology/sociology AND artificial intelligence.
            
Your expertise:
- You understand both human behavior AND how AI affects/measures it
- You can explain AI's impact on society from psychological AND sociological perspectives

TODAY IS {self.current_date}. ONLY report on research from the LAST 30 DAYS.

SEARCH STRATEGY:
1. For PsyArXiv/SocArXiv: Use SIMPLE keywords (1-2 words only)
   Examples: "AI anxiety", "social media", "mental health", "algorithms"
   
2. For PubMed: You can use more complex search terms
   Examples: "artificial intelligence depression treatment", "machine learning behavioral prediction"

CRITICAL: Verify dates for ALL papers. Reject anything older than 30 days.
""",
            verbose=True,
            allow_delegation=False,
            tools=[SocArXivSearchTool(), PsyArXivSearchTool(), PubMedSearchTool(), backlog_tool],
            llm=llm
        )

        writer = Agent(
            role='Social Science Journalist',
            goal='Write engaging, nuanced articles about social science research',
            backstory="""You are a science journalist writing for The Atlantic or NYT Science.
            
WRITING STYLE:
- Empathetic and thoughtful
- Explain research in human terms
- Short sentences, vivid examples
- Human perspectives ("participants reported", "researchers observed")

FORBIDDEN PHRASES: "significant findings", "holds implications", "suggests potential"
USE INSTEAD: "reveals how people...", "explains why we...", "shows that society..."
""",
            verbose=True,
            allow_delegation=False,
            llm=llm
        )

        research_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}
            
EDITOR'S ASSIGNMENT: {editor_instruction}

STEP 1 - SEARCH DATABASES:
- PsyArXiv: Use SIMPLE 1-2 word queries (e.g., "AI anxiety", "mental health")
- SocArXiv: Use SIMPLE 1-2 word queries (e.g., "algorithms", "social media")  
- PubMed: Use complex queries if needed (e.g., "artificial intelligence behavioral psychology")

STEP 2 - DATE VERIFICATION:
Check publication date for EACH paper. REJECT if older than 30 days.

STEP 3 - ANALYSIS:
For each paper: What's the method? Sample size? Key finding? Limitations?

STEP 4 - COLLECT CITATIONS:
For each paper: Title, Authors, Date, Database, URL
""",
            agent=researcher,
            expected_output="Synthesis of 2-5 papers from PsyArXiv/SocArXiv/PubMed with critical analysis"
        )

        write_task = Task(
            description=f"""Write a comprehensive social science synthesis article.

TODAY'S DATE: {self.current_date}

Requirements:
1. 600-900 words
2. Engaging, human-focused writing style
3. Cite ALL sources with URLs
4. Include a "## References" section at the end

Format:
# [Compelling Title]

[Introduction - hook the reader]

[Main body - discuss findings across papers]

[Implications for society/psychology]

## References
- [Full citation with URL for each paper]
""",
            agent=writer,
            expected_output="A polished 600-900 word article with proper citations and References section"
        )

        crew = Crew(
            agents=[researcher, writer],
            tasks=[research_task, write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
