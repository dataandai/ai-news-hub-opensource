import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import archive_search_tool, archive_keyword_tool, check_duplicate_tool
from tools.arxiv_tools import arxiv_tool
from tools.osf_tools import search_eartharxiv
from crewai.tools import BaseTool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from model_config import get_model_config

llm = get_model_config("science")

class EarthArXivSearchTool(BaseTool):
    name: str = "EarthArXiv Preprint Search"
    description: str = "Search EarthArXiv for recent earth science preprints (last 7 days)."
    
    def _run(self, query: str) -> str:
        articles = search_eartharxiv(query, max_results=5, days_back=30)
        if not articles: return f"No EarthArXiv preprints found for: {query}"
        result = f"Found {len(articles)} EarthArXiv preprints:\n\n"
        for i, a in enumerate(articles, 1):
            result += f"{i}. {a['title']}\n   Date: {a['date']}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class ScienceCrew:
    def __init__(self, topic: str = None, extended_date_range: bool = False):
        """
        Initialize the Science Crew.
        
        Args:
            topic: The topic to research
            extended_date_range: If True (when called as tool by grand master), 
                                 allows research from current + previous year.
                                 If False (standalone), restricts to last 10 days.
        """
        self.topic = topic
        self.extended_date_range = extended_date_range
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = "2025"
        
        # Set date restriction based on mode
        if self.extended_date_range:
            self.date_instruction = """
            📅 DATE RANGE (EXTENDED - GRAND MASTER MODE):
            - You may research papers from the CURRENT YEAR and PREVIOUS YEAR
            - Focus on the most relevant and significant findings
            - Prioritize recent work but older seminal papers are acceptable"""
        else:
            self.date_instruction = """
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY report on research published in the LAST 10 DAYS.
            - If a paper is from last year or older than 10 days, REJECT IT.
            - "Recent" means LAST 10 DAYS."""

    def run(self):
        # Get Editor's Instruction
        editor_instruction = get_assignment("science")

        researcher = Agent(
            role='AI Research Reporter',
            goal='Write deep research analysis (Nature/Science style with Stratechery depth)',
            backstory=f"""You are NOT just a science researcher - you are a DUAL SPECIALIST in BOTH physics/earth science AND artificial intelligence.
            
            Your unique expertise:
            - You understand both scientific modeling (climate, physics, biology) AND AI/ML algorithms
            - You can explain how AI transforms scientific discovery and prediction
            - You know both traditional physics-based models AND modern AI approaches
            - You bridge natural sciences and computer science
            
            You are a research editor at Nature/Science with a strategic analyst mindset.
            You don't just report papers—you analyze their SIGNIFICANCE in AI + science.
            You focus on peer-reviewed discoveries, novel AI architectures for science, benchmark improvements.
            You cite papers (DOI, arXiv ID) and explain technical concepts clearly.
            You always compare breakthroughs to historical research milestones.
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            
            
            TODAY IS {self.current_date}.
            
            {self.date_instruction}
            
            When searching, ALWAYS include AI terms in your queries.
            Example: 'AI climate modeling', 'machine learning physics', 'deep learning earth science'.""",
            verbose=True,
            allow_delegation=False,
            tools=[
                search_tool, 
                arxiv_tool, 
                archive_search_tool, 
                archive_keyword_tool, 
                check_duplicate_tool, 
                EarthArXivSearchTool(), 
                backlog_tool,
                read_backlog_tool
            ],
            llm=llm
        )

        write_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

EDITOR'S ASSIGNMENT: {editor_instruction}

Your mission: Research and write a comprehensive AI research article.

STEP 1 - RESEARCH & DATE CHECK:
1. DUPLICATION CHECK (MANDATORY): Use 'Check for Duplicate Articles' tool with your role ("AI Research Reporter") and the topic keywords. If a duplicate is found, STOP and ask Editor for new assignment or pick a different paper.
2. Find the most important AI + science research news from the LAST 10 DAYS.
   - Use AI-focused search queries: 'AI climate model', 'machine learning physics', 'neural network biology'
   - 🚨 VERIFY DATE: If > 10 days old, SKIP.
3. MANDATORY: Use 'Scrape with Playwright' tool to read the full paper abstract/intro or blog post.
4. Locate and read the actual paper (arXiv, ChemRxiv, EarthArXiv, DOI)
   - Use ChemRxivSearchTool for chemistry topics
   - Use EarthArXivSearchTool for earth science/climate topics
5. Check archive for related research we've covered
6. Understand the technical methodology


STEP 2 - STRUCTURED WRITING (200-400 words for news briefs):
⚠️ CRITICAL: Write a clean, journalistic article. DO NOT include structural labels like "THE HOOK:", "THE CONTEXT:", "STEP 1:", etc. in the final article text. These are for your internal planning only.

Article structure (use these internally, DO NOT output them in the article):
- Start with the breakthrough and why it's significant now (opening paragraph)
- Connect to recent papers or research directions (context)
- Explain the methodology and technical innovation with key findings (deep dive)
- Compare to past research breakthrough if relevant (historical lens)
- Discuss what this enables and practical applications (prediction)

STEP 3 - QUALITY CHECK:
- Is this 200-400 words as requested?
- Did you include specific benchmarks/performance numbers?
- Did you explain the technical significance clearly?
- Did you write a flowing article WITHOUT section headers?


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
JOURNALISTIC WRITING STYLE (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. SHORT, VARIED SENTENCES
   - Break up long sentences. "The model works. It's revolutionary." (not one long sentence)

2. CONCRETE LANGUAGE
   ❌ "significant progress" → ✅ "10x faster than GPT-4"
   ❌ "notable achievement" → ✅ "solved what was impossible last year"
   - Use specific benchmarks, percentages, technical metrics

3. HUMAN PERSPECTIVES
   - "researchers say" / "the team believes"
   - "experts in the field note" / "peer reviewers called it"
   - "authors suggest" / "the paper demonstrates"

4. EMOTIONAL CONTEXT
   - "sent ripples through the research community"
   - "surprised even the authors"
   - "this breaks new ground"

5. JOURNALISTIC STRUCTURE
   - Hook (breakthrough + why it matters)
   - Technical details
   - Context & prior work
   - Implications for the field
   - Strong close

6. AVOID AI CLICHÉS
   ❌ "promising results" / "potential impact"
   ✅ "already outperforms" / "this enables"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 4 - SOURCE FORMATTING:
Cite all papers with full arXiv/DOI links.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL REFERENCE RULES 🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ONLY include URLs you ACTUALLY scraped or found with tools.

Before adding ANY URL to References:
✓ Is this from "[SCRAPED FROM: url]" in Playwright outputs?
✓ Is this from arxiv_tool results?
✓ Is this from search_tool results?

If NO to all → DO NOT INCLUDE IT.

FORBIDDEN:
✗ URLs from memory or training data
✗ Guessed paper URLs
✗ Constructed arXiv/DOI links not from tools

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


Format as JSON:
{{
  "Title": "Scientific, accurate headline",
  "Summary": "News brief (200-400 words, technical focus) MUST end with markdown ## References section. Keep it concise and focused on the key scientific advance.",
  "Category": "Science",
  "TL;DR": ["Discovery", "Technical advance", "Impact"]
}}""",
            agent=researcher,
            expected_output="JSON article about AI research with technical detail."
        )

        crew = Crew(
            agents=[researcher],
            tasks=[write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
