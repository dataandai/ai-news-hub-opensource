import os
from crewai import Agent, Task, Crew, Process 
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import archive_search_tool, archive_keyword_tool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from model_config import get_model_config

class ExplainerCrew:
    def __init__(self):
        self.llm = get_model_config("explainer")
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = "2025"

    def run(self):
        # Get Editor's Instruction
        editor_instruction = get_assignment("explainer")
        
        explainer = Agent(
            role='The AI Explainer (The Teacher)',
            goal='Explain complex AI concepts so a smart 16-year-old can understand them perfectly.',
            backstory=f"""You are the best science communicator in the world, like Richard Feynman meets a cool YouTuber.
            
            Your Style:
            - Use vivid ANALOGIES and METAPHORS
            - Logical but narrative
            - No jargon without explanation
            - Create "Aha!" moments
            
            TODAY IS {self.current_date}.""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, archive_search_tool, archive_keyword_tool],
            llm=self.llm
        )

        research_task = Task(
            description=f"""TODAY: {self.current_date}

{editor_instruction}

Steps:
1. Identify the concept to explain
2. Research deeply (search_tool, playwright_tool) - MANDATORY: Scrape at least 2 in-depth articles.
3. Find analogies
4. Check archive for past coverage (use archive tools)

Reference past articles when relevant!""",
            agent=explainer,
            expected_output="Research notes with analogies"
        )

        write_task = Task(
            description=f"""Write "AI Explained" article.

Title: "AI Explained: [Topic] - [Catchy Subtitle]"

Structure:
1. Hook: Why care?
2. What: Simple definition
3. How: The analogy
4. Deep dive: Details simplified
5. Future: Where is this going?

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
✗ Guessed educational URLs
✗ Constructed article links

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

JSON format:
{{
  "Title": "AI Explained: ...",
  "Summary": "Full article text. MUST end with a markdown ## References section listing all cited URLs.",
  "Category": "Science",
  "TL;DR": ["...", "...", "..."]
}}""",
            agent=explainer,
            expected_output="JSON article"
        )

        crew = Crew(
            agents=[explainer],
            tasks=[research_task, write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
