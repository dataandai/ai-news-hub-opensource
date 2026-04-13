import os
from crewai import Agent, Task, Crew, Process
from tools.arxiv_tools import arxiv_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import check_duplicate_tool
from tools.knowledge_graph_tool import KnowledgeGraphTool
from rate_limiter import gemini_rate_limiter
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from tools.get_ordered_references_tool import get_ordered_references_tool
from model_config import get_model_config

llm = get_model_config("arxiv")

class ArxivCrew:
    def __init__(self, topic: str = "artificial intelligence"):
        self.topic = topic
        # Get current date from timeanddate.com
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except Exception as e:
            print(f"❌ Failed to fetch date: {e}")
            from datetime import datetime
            self.current_date = datetime.now().strftime("%Y %B %d")

    def run(self):
        researcher = Agent(
            role='arXiv Research Scout',
            goal=f'Find the most impactful recent arXiv papers on {self.topic}',
            backstory=f"""You are NOT just a computer scientist - you are a DUAL SPECIALIST in BOTH theoretical CS AND cutting-edge artificial intelligence.
            
            Your unique expertise:
            - You understand both classical CS theory AND modern AI/ML algorithms
            - You can explain how new AI research advances theoretical foundations
            - You know computational complexity AND how AI changes algorithm design
            - You bridge theoretical computer science and applied AI research
            
            You are a PhD researcher who monitors arXiv daily for AI breakthroughs.
            TODAY IS {self.current_date} (verified from timeanddate.com).
            
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY select papers published/updated in the LAST 10 DAYS.
            - If a paper is from last year, REJECT IT.
            - "Recent" means LAST 10 DAYS.
            
            Focus on AI/ML papers: cs.AI, cs.LG, cs.CL, cs.CV, stat.ML categories.
            You know which AI papers will become influential before they trend.
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            """,
            verbose=True,
            allow_delegation=False,
            tools=[arxiv_tool, check_duplicate_tool, KnowledgeGraphTool(), backlog_tool],
            llm=llm
        )

        writer = Agent(
            role='Scientific Insight Writer',
            goal='Translate cutting-edge research into accessible insights with strategic depth',
            backstory="""You write for Quanta Magazine and distill.pub.
            You make complex research understandable without dumbing it down.""",
            verbose=True,
            allow_delegation=False,
            tools=[read_backlog_tool, get_ordered_references_tool],
            llm=llm
        )

        search_task = Task(
            description=f"""TODAY'S VERIFIED DATE: {self.current_date}

STEP 0: DUPLICATION CHECK (MANDATORY)
Before searching, use 'Check for Duplicate Articles' tool with your role ("arXiv Research Scout") and the topic keywords. If a duplicate is found, STOP and select a different research area.

Search arXiv for the top 3 most impactful papers on {self.topic} from the LAST 7 DAYS.
- 🚨 MANDATORY: You MUST call the search tool with `days_back=7`.
- Example: `arxiv_tool(query="...", days_back=7)`
- 🚨 VERIFY DATE: Check the "Submitted" or "Updated" date. If > 7 days old, SKIP.

Focus on papers with novel architectures, surprising empirical results, or theoretical breakthroughs.
Return paper IDs and abstracts from the current time period.""",
            agent=researcher,
            expected_output="List of 3 arXiv papers with IDs and abstracts from current time period."
        )

        write_task = Task(

            agent=writer,
            expected_output="JSON article about arXiv research.",
            description=f"""TODAY'S DATE: {self.current_date}

Write a comprehensive research article about the arXiv papers found.

⚠️ CRITICAL: Write a clean, journalistic article. DO NOT include structural labels like "THE HOOK:", "THE CONTEXT:", "STEP 1:", etc. in the final article text. These are for your internal planning only.

Article structure (use these internally, DO NOT output them in the article):
- Start with a strong opening about the breakthrough and why it matters now (100 words)
- Provide context connecting to recent AI trends (150 words)
- Deep dive into the methodology and key results (250 words) 
- Discuss implications for the future of AI (100 words)
- End with mandatory ## References section

STEP 3: MANDATORY REFERENCES SECTION IN ARTICLE TEXT
- The article Summary MUST end with a "## References" section in markdown format.
- List all arXiv URLs as a numbered list.
- Example format:
  
  ## References
  1. https://arxiv.org/abs/2024.12345
  2. https://other-verified-url.com

- You MUST also include these same URLs in the JSON "References" field.
- DO NOT hallucinate URLs. Only use the ones provided by the Scout.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Format as JSON:
{{
  "Title": "Research: [Compelling, accurate headline]",
  "Summary": "Full article text (600-800 words) ending with ## References section. Write as a flowing article WITHOUT section headers like 'THE HOOK' or 'THE CONTEXT'. Use markdown for formatting.",
  "Category": "Research",
  "TL;DR": ["Key finding 1", "Key finding 2", "Why it matters"]
}}"""
        )

        crew = Crew(
            agents=[researcher, writer],
            tasks=[search_task, write_task],
            verbose=True,
            process=Process.sequential
        )

        # Wait for rate limiter before making API calls
        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
