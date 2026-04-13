import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import check_duplicate_tool
from tools.backlog_tool import backlog_tool
from model_config import get_model_config

class NewsCrew:
    def __init__(self, topic: str):
        self.topic = topic
        self.llm = get_model_config("news")
        # Get current date from timeanddate.com
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except Exception as e:
            print(f"❌ Failed to fetch date: {e}")
            from datetime import datetime
            self.current_date = datetime.now().strftime("%Y %B %d")

    def run(self):
        # 1. The Scout (Researcher)
        scout = Agent(
            role='Senior AI News Researcher',
            goal=f'Uncover the latest breaking news and research papers about {self.topic}',
            backstory=f"""You are an elite intelligence scout for a top-tier AI news agency. 
            TODAY IS {self.current_date} (verified from timeanddate.com).
            You MUST search for news from the current month and year. Add the year and month from today's date to ALL search queries.
            Your job is to scour the internet for the most important developments. 
            You ignore marketing fluff and focus on hard technical breakthroughs and significant business moves.
            You MUST use the 'Scrape with Playwright' tool to read the full content of every key source you find.
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            CRITICAL: Include "{self.current_date}" or the month/year from it in your search queries for recent results.""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, check_duplicate_tool, backlog_tool],
            llm=self.llm
        )

        # 2. The Journalist (Writer)
        journalist = Agent(
            role='Senior Tech Journalist',
            goal='Write a concise, engaging news summary based on the research with strategic depth',
            backstory="""You are a veteran tech journalist known for your "Modern Data Terminal" style. 
            You write short, punchy summaries (TL;DR) and explain complex technical concepts simply. 
            You always cite your sources.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )

        # Tasks
        task_search = Task(
            description=f"""TODAY'S VERIFIED DATE: {self.current_date}

Search for the top 3 most important news items about {self.topic} from recent days/weeks.
CRITICAL: Add the month and year from today's date ({self.current_date}) to your search queries to get recent results.

STEP 0: DUPLICATION CHECK (MANDATORY)
Before searching, use 'Check for Duplicate Articles' tool with your role ("Senior AI News Researcher") and the topic keywords ("{self.topic}").
If a duplicate is found, you MUST change your focus to a different aspect or sub-topic of {self.topic}.

Focus on:
1. New LLM releases or architecture leaks from this month
2. Major investments or acquisitions in AI from this month  
3. Scientific breakthroughs from this month (e.g. AlphaFold, new reasoning methods)

Return a list of links and brief descriptions from the current time period.""",
            agent=scout,
            expected_output="A list of 3 relevant news items with URLs from the current time period."
        )

        task_write = Task(
            description=f"""TODAY'S DATE: {self.current_date}

Your mission: Write a comprehensive news article based on the Scout's research.

STEP 1 - REVIEW RESEARCH:
Examine the news items found by the Scout from the current time period.



STEP 2 - STRUCTURED WRITING (600-800 words):
⚠️ CRITICAL: Write a clean, journalistic article. DO NOT include structural labels like "THE HOOK:", "THE CONTEXT:", etc. in the final article text.

Article structure (use internally, DO NOT output these labels):
- Start with what happened and why it's significant now
- Connect to recent developments and show patterns
- Core analysis with key data and numbers
- Compare to past analogous events
- Predict where this leads in 6-12 months

STEP 3 - QUALITY CHECK:
- Is this between 600-800 words?
- Did you include historical parallel?
- Did you cite specific data/numbers?
- Did you write a flowing article WITHOUT section headers?
STEP 3 - SELF-REVIEW & EXPANSION:
- Does this article tell the complete story?
- What context or background is missing?
- Add 2-3 more paragraphs on:
  * Historical context
  * Industry impact
  * What happens next

STEP 4 - SOURCE FORMATTING:
Include all source URLs as full links.

Format as JSON:
{{
  "Title": "Catchy but accurate headline",
  "Summary": "Full article (600-800 words, journalistic depth)",
  "Category": "Business, Science, or Coding",
  "TL;DR": ["Key point 1", "Key point 2", "Key point 3"],
  "SourceURL": "https://direct-link-to-source.com"
}}""",
            agent=journalist,
            expected_output="A structured JSON summary of the top news story with comprehensive coverage."
        )

        # Crew
        crew = Crew(
            agents=[scout, journalist],
            tasks=[task_search, task_write],
            verbose=True,
            process=Process.sequential
        )

        result = crew.kickoff()
        return result
