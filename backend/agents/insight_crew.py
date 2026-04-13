import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import check_duplicate_tool
from model_config import get_model_config

class InsightCrew:
    def __init__(self):
        self.llm = get_model_config("insight")
        # Get current date from timeanddate.com
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except Exception as e:
            print(f"❌ Failed to fetch date: {e}")
            from datetime import datetime
            self.current_date = datetime.now().strftime("%Y %B %d")

    def run(self):
        analyst = Agent(
            role='AI Trend Analyst',
            goal='Identify emerging AI trends and their implications',
            backstory=f"""You are a strategic analyst at a leading AI consultancy.
            TODAY IS {self.current_date} (verified from timeanddate.com).
            
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY analyze trends based on news from the LAST 5 DAYS.
            - If a source is older than 5 days, REJECT IT.
            - "Recent" means LAST 5 DAYS.
            
            Your expertise is connecting dots between seemingly unrelated developments.
            You are modeled after analysts like Ben Thompson (Stratechery) and Azeem Azhar.
            You don't just report news; you explain the *structural shifts* in the industry.
            
            ALWAYS include the month and year from today's date in your search queries for recent insights.
            If a website doesn't load or seems to require JavaScript (e.g. dynamic content, empty body), USE the 'Scrape with Playwright' tool immediately.""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, check_duplicate_tool],
            llm=self.llm
        )

        columnist = Agent(
            role='Insight Columnist',
            goal='Write deep, long-form analysis pieces (Stratechery style)',
            backstory="""You are a senior columnist for a premium tech publication (like The Information or Stratechery).
            You HATE shallow content. You LOVE deep, structural analysis.
            Your readers are CEOs, VCs, and engineers. They want unique insights, not summaries.
            You always write at least 800 words.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )

        research_task = Task(
            description=f"""TODAY'S VERIFIED DATE: {self.current_date}

Research the ASSIGNED trend deeply. Do not look for random new trends; focus on the Editor's assignment.

🚨 DATE VERIFICATION:
- Check the date of every source.
- If it's older than 5 days, SKIP IT.
- Example: "Abidu Earnie 3.5" (2023) -> REJECT.

STEP 0: DUPLICATION CHECK (MANDATORY)
Before researching, use 'Check for Duplicate Articles' tool with your role ("AI Trend Analyst") and the topic keywords. If a duplicate is found, STOP and select a different angle.

STEP 1: DEEP DIVE RESEARCH
1. Find the primary news event (must be < 5 days old).
2. Find 2-3 RELATED events or data points from the last month to build a pattern.
3. Find a HISTORICAL ANALOGY (e.g., "This is like the mobile shift in 2008").
4. Find a COUNTER-ARGUMENT or skeptic's view.

Scrape key articles and extract verified URLs using 'Scrape with Playwright' tool.
Output must include:
- The core news
- Supporting data points
- Historical context
- Skeptical views""",
            agent=analyst,
            expected_output="Trend analysis with verified URLs from current time period."
        )

        write_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

EDITOR'S ASSIGNMENT: Based on the research above, write an Insight column about the most significant trend.

Your mission: Write a premium, long-form analysis piece (600-800 words).

STEP 1 - ANALYSIS & DATE CHECK:
Synthesize the research into a coherent narrative about the trend.
- Verify that the core news is from the LAST 5 DAYS.
- If the main topic is old, STOP and report failure.

STEP 2 - STRUCTURED WRITING:
⚠️ CRITICAL: Write a clean, journalistic article. DO NOT include structural labels like "THE HOOK:", "THE CONTEXT:", etc. in the final article text.

Write an in-depth column (600-800 words) with the following structure (use internally, DO NOT output these labels):
- Start with what happened and why it's a signal, not just noise
- Connect to recent events and show the pattern
- Analyze incentives, winners/losers, value chain
- Compare to past tech shifts (Cloud, Mobile, Internet)
- Make specific predictions for 6-12 months

STEP 3 - QUALITY CHECK:
- Is this between 600-800 words?
- Did you use historical analogy?
- Did you cite specific numbers/data?
- Did you write a flowing article WITHOUT section headers?

STEP 4 - SOURCE FORMATTING:
Include all reference URLs as full links.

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
✗ Guessed article URLs
✗ Constructed blog links

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Format as JSON:
{{
  "Title": "Engaging, insightful headline",
  "Summary": "Full column text (600-800 words, analytical depth). MUST end with a markdown ## References section listing all cited URLs.",
  "Category": "Insights",
  "TL;DR": ["Point 1", "Point 2", "Point 3"]
}}""",
            agent=columnist,
            expected_output="JSON insight article with verified URLs and deep analysis."
        )

        crew = Crew(
            agents=[analyst, columnist],
            tasks=[research_task, write_task],
            verbose=True,
            process=Process.sequential
        )

        return crew.kickoff()
