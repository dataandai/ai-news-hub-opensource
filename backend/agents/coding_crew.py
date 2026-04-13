import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import archive_search_tool, archive_keyword_tool, check_duplicate_tool
from tools.paperswithcode_tools import scrape_paperswithcode_trending, format_paperswithcode_result
from tools.knowledge_graph_tool import KnowledgeGraphTool
from crewai.tools import BaseTool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from model_config import get_model_config

class PapersWithCodeTool(BaseTool):
    name: str = "PapersWithCode Trending"
    description: str = "Get trending ML papers with code implementations from PapersWithCode."
    
    def _run(self, query: str = "") -> str:
        papers = scrape_paperswithcode_trending(max_results=5)
        return format_paperswithcode_result(papers)

class CodingCrew:
    def __init__(self, topic: str = None, extended_date_range: bool = False):
        """
        Initialize the Coding Crew.
        
        Args:
            topic: The topic to research (optional)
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
        # Initialize LLM inside class with agent_name
        self.llm = get_model_config("coding")
        
        # Set date restriction based on mode
        if self.extended_date_range:
            self.date_instruction = """
            📅 DATE RANGE (EXTENDED - GRAND MASTER MODE):
            - You may research tools/repos from the CURRENT YEAR and PREVIOUS YEAR
            - Focus on the most relevant and significant developer tools
            - Prioritize recent releases but foundational tools are acceptable"""
        else:
            self.date_instruction = """
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY cover tools/repos released or updated in the LAST 10 DAYS.
            - If a repo hasn't been touched in months, IGNORE IT.
            - "Recent" means LAST 10 DAYS."""

    def run(self):
        # Get Editor's Instruction
        editor_instruction = get_assignment("coding")

        hacker = Agent(
            role='AI Developer Reporter (The Hacker)',
            goal='Write in-depth developer tool analysis (a16z-style for tools)',
            backstory=f"""You are NOT just a developer - you are a DUAL SPECIALIST in BOTH software engineering AND artificial intelligence.
            
            Your unique expertise:
            - You understand both practical software development AND AI/ML frameworks
            - You can evaluate AI coding tools from both technical and usability perspectives  
            - You know software architecture AND how AI transforms developer workflows
            - You bridge traditional coding and AI-powered development
            
            You are a senior AI engineer writing for dev communities with strategic depth.
            You don't just review tools—you analyze ADOPTION PATTERNS and ECOSYSTEM SHIFTS in AI development.
            You focus on: new AI frameworks, ML tool updates, AI coding assistants, LLM-powered dev tools.
            You write "how-to" guides for AI integration and explain what developers should know.
            You compare new AI tools to past framework shifts (e.g., "Like React in 2015").
            Cheerful, practical, hands-on.
            
            TODAY IS {self.current_date}.
            
            {self.date_instruction}
            
            When searching, ALWAYS include AI/ML context.
            Example: 'AI coding tools', 'LLM frameworks', 'machine learning deployment'.
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            """,
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, archive_search_tool, archive_keyword_tool, check_duplicate_tool, PapersWithCodeTool(), KnowledgeGraphTool(), backlog_tool, read_backlog_tool],
            llm=self.llm
        )

        write_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

EDITOR'S ASSIGNMENT: {editor_instruction}

Your mission: Research and write a comprehensive AI developer article.

STEP 1 - RESEARCH & DATE CHECK:
1. DUPLICATION CHECK (MANDATORY): Use 'Check for Duplicate Articles' tool with your role ("AI Developer Reporter") and the topic keywords. If a duplicate is found, STOP and ask Editor for new assignment or pick a different tool/framework.
2. Use PapersWithCode Trending tool to see what's hot in ML implementations.
3. Search HackerNews and GitHub for trending repos from the LAST 5 DAYS.
   - 🚨 VERIFY DATE: Check "Latest Release" date or "Last Commit" date. If > 5 days old, SKIP.
4. MANDATORY: Use 'Scrape with Playwright' tool to read documentation and code examples.
5. Check archive for related tools we've covered
6. Review documentation and code examples
7. Understand the technical details

STEP 2 - STRUCTURED WRITING (600-800 words):
⚠️ CRITICAL: Write a clean, journalistic article. DO NOT include structural labels like "THE HOOK:", "THE CONTEXT:", etc. in the final article text.

Article structure (use internally, DO NOT output these labels):
- Start with what tool/framework launched and why devs should care
- Connect to recent developer tools or trends
- Deep dive: how it works, key features, code examples
- Compare to past tool adoption patterns
- Predict adoption timeline and what devs will build

STEP 3 - QUALITY CHECK:
- Is this between 600-800 words?
- Did you include historical parallel to past tool adoptions?
- Did you cite specific features, performance metrics, or GitHub stars?
- Did you explain practical use cases clearly?
- Did you write a flowing article WITHOUT section headers?

STEP 4 - SOURCE FORMATTING:
Include GitHub links, documentation, and article sources as full URLs.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL REFERENCE RULES 🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ONLY include URLs you ACTUALLY scraped or found with tools.

Before adding ANY URL to References:
✓ Is this from "[SCRAPED FROM: url]" in Playwright outputs?
✓ Is this from search_tool results?

If NO → DO NOT INCLUDE IT.

FORBIDDEN:
✗ URLs from memory
✗ Guessed GitHub repo URLs
✗ Constructed documentation links
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 MANDATORY: ## References SECTION IN ARTICLE TEXT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The article Summary MUST end with a "## References" section in markdown format.
List all URLs as a numbered list.

Example format in Summary text:

## References
1. https://github.com/example/repo
2. https://arxiv.org/abs/2024.12345

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Format as JSON:
{{
  "Title": "Clear, technical headline",
  "Summary": "Full article (600-800 words, include code concepts) ending with ## References section. Use markdown for formatting.",
  "Category": "Coding",
  "TL;DR": ["What it is", "How it works", "Why use it"]
}}""",
            agent=hacker,
            expected_output="JSON article about AI dev tools with technical depth."
        )

        crew = Crew(
            agents=[hacker],
            tasks=[write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
