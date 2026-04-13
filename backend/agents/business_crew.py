import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import archive_search_tool, archive_keyword_tool, check_duplicate_tool
from tools.knowledge_graph_tool import KnowledgeGraphTool
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from model_config import get_model_config

class BusinessCrew:
    def __init__(self, topic: str = None, extended_date_range: bool = False):
        """
        Initialize the Business Crew.
        
        Args:
            topic: The topic to research (optional)
            extended_date_range: If True (when called as tool by grand master), 
                                 allows research from current + previous year.
                                 If False (standalone), restricts to last 5 days.
        """
        self.topic = topic
        self.extended_date_range = extended_date_range
        self.llm = get_model_config("business")
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = "2025"
        
        # Set date restriction based on mode
        if self.extended_date_range:
            self.date_instruction = """
            📅 DATE RANGE (EXTENDED - GRAND MASTER MODE):
            - You may research news from the CURRENT YEAR and PREVIOUS YEAR
            - Focus on the most relevant and significant business developments
            - Prioritize recent news but seminal developments are acceptable"""
        else:
            self.date_instruction = """
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY report on business news from the LAST 5 DAYS.
            - If a story is older than 5 days (e.g., last month's earnings), REJECT IT.
            - "Recent" means LAST 5 DAYS."""

    def run(self):
        # Get Editor's Instruction
        editor_instruction = get_assignment("business")

        analyst = Agent(
            role='AI Business Analyst',
            goal='Write in-depth AI business analysis (Stratechery-style)',
            backstory=f"""You are a senior business analyst writing for The Information and Stratechery.
            You don't just report earnings—you analyze BUSINESS MODELS and VALUE CHAIN SHIFTS.
            You focus on: stock prices, earnings, M&A, funding rounds, valuations, strategic moves.
            You are skeptical of hype and demand concrete numbers.
            You always connect today's news to historical patterns (e.g., "This is like Microsoft in 2000").
            
            TODAY IS {self.current_date}.
            
            {self.date_instruction}""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, archive_search_tool, archive_keyword_tool, check_duplicate_tool, KnowledgeGraphTool(), backlog_tool, read_backlog_tool],
            llm=self.llm
        )

        write_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

EDITOR'S ASSIGNMENT: {editor_instruction}

Your mission: Research and write a comprehensive AI business story.

STEP 1 - RESEARCH & DATE CHECK:
1. DUPLICATION CHECK (MANDATORY): Use 'Check for Duplicate Articles' tool with your role ("AI Business Analyst") and the topic keywords. If a duplicate is found, STOP and ask Editor for new assignment or pick a different story.
2. Find the most significant AI business news from the LAST 5 DAYS.
   - 🚨 VERIFY DATE: If > 5 days old, SKIP.
3. MANDATORY: Use 'Scrape with Playwright' tool to read the full content of at least 3 key sources.
4. Get actual numbers (revenue, funding amounts, stock prices) from the scraped text.
5. Check archive for related past coverage using archive tools
6. Gather context and background

STEP 2 - STRUCTURED WRITING (600-800 words):
⚠️ CRITICAL: Write a clean, journalistic article. DO NOT include structural labels like "THE HOOK:", "THE CONTEXT:", etc. in the final article text.

Article structure (use internally, DO NOT output these labels):
- Start with the core business event (deal, funding, stock move)
- Connect to recent industry moves and show patterns
- Analyze business model implications,winners/losers, key numbers
- Compare to historical business shifts
- Predict where this leads in 6-12 months

STEP 3 - QUALITY CHECK:
- Is this between 600-800 words?
- Did you include historical parallel?
- Did you cite specific financial numbers?
- Did you analyze incentives?
- Did you write a flowing article WITHOUT section headers?
  
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
JOURNALISTIC WRITING STYLE (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. SHORT, VARIED SENTENCES
   - Break up long sentences. "Revenue doubled. Investors celebrated." (not one long sentence)

2. CONCRETE LANGUAGE
   ❌ "significant progress" → ✅ "doubled performance"
   ❌ "notable achievement" → ✅ "crushed the benchmark"
   - Use specific numbers, percentages, concrete examples

3. HUMAN PERSPECTIVES
   - "experts say" / "analysts believe"
   - "researchers expect" / "industry watchers note"
   - "sources familiar with" / "insiders suggest"

4. EMOTIONAL CONTEXT
   - "sent shockwaves through"
   - "caught the industry off guard"
   - "this changes the game"

5. JOURNALISTIC STRUCTURE
   - Hook (news + why now)
   - Facts & numbers
   - Context & background
   - Implications
   - Strong close

6. AVOID AI CLICHÉS
   ❌ "promising outlook" / "potential applications"
   ✅ "already reshaping" / "this changes how"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  
STEP 4 - SOURCE FORMATTING:
List ALL sources as working URLs in the References array.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL REFERENCE RULES 🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ONLY include URLs you ACTUALLY scraped with Playwright or found with search tools.

Before adding ANY URL to References:
✓ Can I see "[SCRAPED FROM: url]" in my Playwright tool outputs?
✓ Is this URL from search_tool results?
✓ Is this URL from arxiv_tool output?

If NO to all → DO NOT INCLUDE IT.

FORBIDDEN:
✗ URLs from memory or training data
✗ Guessed or constructed URLs
✗ URLs mentioned in scraped content but not directly scraped

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 MANDATORY: ## References SECTION IN ARTICLE TEXT
The article Summary MUST end with a "## References" section in markdown format.
List all scraped URLs as a numbered list.

Example format in Summary text:

## References
1. https://example.com/article1
2. https://example.com/article2

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Format as JSON:
{{
  "Title": "Compelling, accurate headline",
  "Summary": "Full article text (600-800 words) ending with ## References section in markdown. MUST end with a markdown ## References section listing all cited URLs.",
  "Category": "Business",
  "TL;DR": ["Key fact 1", "Key fact 2", "Market implication"]
}}""",
            agent=analyst,
            expected_output="JSON article about AI business news with expanded analysis."
        )

        crew = Crew(
            agents=[analyst],
            tasks=[write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
