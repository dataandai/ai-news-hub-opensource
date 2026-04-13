import os
from crewai import Agent, Task, Crew, Process 
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.osf_tools import search_socarxiv, search_psyarxiv
from crewai.tools import BaseTool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from tools.get_ordered_references_tool import get_ordered_references_tool
from model_config import get_model_config

class SocArXivSearchTool(BaseTool):
    name: str = "SocArXiv Preprint Search"
    description: str = "Search SocArXiv for recent social science preprints (last 7 days)."
    
    def _run(self, query: str) -> str:
        articles = search_socarxiv(query, max_results=5, days_back=30)
        if not articles: return f"No SocArXiv preprints found for: {query}"
        result = f"Found {len(articles)} SocArXiv preprints:\n\n"
        for i, a in enumerate(articles, 1):
            result += f"{i}. {a['title']}\n   Date: {a['date']}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class PsyArXivSearchTool(BaseTool):
    name: str = "PsyArXiv Preprint Search"
    description: str = "Search PsyArXiv for recent psychology preprints (last 7 days)."
    
    def _run(self, query: str) -> str:
        articles = search_psyarxiv(query, max_results=5, days_back=30)
        if not articles: return f"No PsyArXiv preprints found for: {query}"
        result = f"Found {len(articles)} PsyArXiv preprints:\n\n"
        for i, a in enumerate(articles, 1):
            result += f"{i}. {a['title']}\n   Date: {a['date']}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class SocialScienceCrew:
    def __init__(self):
        self.llm = get_model_config("social_science")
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
            goal='Synthesize multiple recent social science papers (psychology OR sociology - not mixed)',
            backstory=f"""You are NOT just a social scientist - you are a DUAL SPECIALIST in BOTH psychology/sociology AND artificial intelligence.
            
            Your unique expertise:
            - You understand both human behavior AND how AI affects/measures it
            - You can explain AI's impact on society from psychological AND sociological perspectives
            - You know both social science research methods AND AI/ML for social data
            - You bridge social sciences and computer science
            
            PERSONALITY: Empathetic, nuanced, societal-aware
            
            EXPERTISE: 
            - PSYCHOLOGY + AI: Cognitive science, behavioral AI, mental health tech, HCI
            - SOCIOLOGY + AI: AI impact on jobs, algorithmic bias, social media effects, human-AI interaction
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            IMPORTANT: When logging a 'READ_ARTICLE' action, the 'description' MUST include the specific Article Title and the 'source_url' MUST be the direct link or DOI. DO NOT just say "Read a paper on SocArXiv".

            CRITICAL: When researching, focus on EITHER psychology OR sociology - DO NOT MIX THEM.
            - If the topic is about individual behavior, cognition, mental health → Use PsyArXiv (Psychology + AI)
            - If the topic is about society, groups, culture, inequality → Use SocArXiv (Sociology + AI)
            
            TODAY IS {self.current_date}.
            
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY report on research published in the LAST 10 DAYS.
            - If a paper is older than 10 days, REJECT IT.
            - Verify publication date for EVERY paper.
            
            When searching, ALWAYS include AI terms.
            Example: 'AI mental health', 'machine learning social media', 'algorithmic bias society'.
            """,
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, SocArXivSearchTool(), PsyArXivSearchTool(), backlog_tool],
            llm=self.llm
        )

        writer = Agent(
            role='Social Science Journalist',
            goal='Write engaging, nuanced articles about social science research',
            backstory="""You are a science journalist writing for The Atlantic, New York Times Science, or Aeon.
            
            WRITING STYLE:
            - Empathetic and thoughtful
            - Explain research in human terms
            - Connect to real-world experiences
            - Short sentences, vivid examples
            - Human perspectives ("participants reported", "researchers observed")
            
            FORBIDDEN PHRASES:
            ❌ "significant findings"
            ❌ "holds implications"
            ❌ "suggests potential"
            
            USE INSTEAD:
            ✅ "reveals how people..."
            ✅ "explains why we..."
            ✅ "shows that society..."
            ✅ "challenges assumptions about..."
            """,
            verbose=True,
            allow_delegation=False,
            tools=[read_backlog_tool, get_ordered_references_tool],
            llm=self.llm
        )

        research_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}
            EDITOR'S ASSIGNMENT: {editor_instruction}
            
            🎯 GOAL: Find and analyze 2-5 RECENT papers (LAST 10 DAYS) from EITHER PsyArXiv OR SocArXiv.
            
            STEP 1 - DETERMINE DISCIPLINE:
            First, decide: Is this a PSYCHOLOGY or SOCIOLOGY topic?
            
            PSYCHOLOGY topics (use PsyArXiv + AI terms):
            - Individual behavior, cognition, perception + AI
            - Mental health tech, AI therapy, well-being apps
            - Human-computer interaction, AI interfaces
            - AI-influenced decision-making, biases
            - AI for learning, memory, attention research
            
            SOCIOLOGY topics (use SocArXiv + AI terms):
            - AI's impact on social structures, institutions
            - Algorithmic bias, AI fairness, justice
            - AI and cultural norms, values
            - AI effects on group behavior, collective action
            - Technology's impact on society (social media AI, etc.)
            
            STEP 2 - MULTI-SOURCE SEARCH:
            1. Search the appropriate database (PsyArXiv OR SocArXiv) for 2-5 papers (LAST 10 DAYS ONLY)
               - Use AI-focused keywords: 'AI mental health', 'machine learning social media', 'algorithmic bias'
               - Look for empirical studies, meta-analyses, or theoretical papers
            
            2. DATE VERIFICATION (CRITICAL):
               - Check publication date for EACH paper
               - If older than 7 days → REJECT and find another
            
            STEP 3 - CRITICAL ANALYSIS (Think like a social scientist):
            For EACH paper, ask:
            
            IF PSYCHOLOGY:
            - ❓ What's the sample size? Is it representative?
            - ❓ What's the experimental design? (RCT, survey, observational, etc.)
            - ❓ Are there confounding variables?
            - ❓ Is this generalizable beyond WEIRD populations? (Western, Educated, Industrialized, Rich, Democratic)
            - ❓ What are the effect sizes?
            - ❓ Are there replication concerns?
            
            IF SOCIOLOGY:
            - ❓ What's the data source? (surveys, ethnography, administrative data, etc.)
            - ❓ What's the theoretical framework?
            - ❓ Are there issues of causality vs. correlation?
            - ❓ How does this relate to power structures?
            - ❓ What populations are studied? Who's excluded?
            - ❓ Are there ethical considerations?
            
            STEP 4 - SYNTHESIS (Compare across papers):
            - What do ALL papers agree on? (Consensus)
            - Where do they contradict? (Controversy)
            - What's the combined significance for understanding human behavior/society?
            - What's missing from the research?
            
            STEP 5 - COLLECT PRECISE CITATIONS:
            For EACH paper:
            - Full author list (First Author et al.)
            - Database (PsyArXiv or SocArXiv)
            - DOI
            - Publication date
            - Direct URL
            
            OUTPUT FORMAT:
            ```
            DISCIPLINE: [Psychology OR Sociology]
            
            SYNTHESIS SUMMARY:
            - Main finding across all papers: [...]
            - Consensus: [...]
            - Contradictions: [...]
            - Significance for [psychology/sociology]: [...]
            
            PAPER 1:
            - Citation: [Author et al., PsyArXiv/SocArXiv 2024, DOI: ...]
            - URL: [...]
            - Key finding: [...]
            - Method: [...]
            - Sample: [...]
            - Limitations: [...]
            
            PAPER 2:
            [same structure]
            
            [etc. for 2-5 papers]
            
            CRITICAL QUESTIONS:
            - What's overstated?
            - What needs replication?
            - What are the ethical implications?
            ```
            """,
            agent=researcher,
            expected_output="Synthesis of 2-5 papers from EITHER PsyArXiv OR SocArXiv (not mixed) with critical analysis"
        )

        write_task = Task(
            description=f"""Write a professional social science synthesis article.
            
            📋 REQUIREMENTS:
            - Length: 800-1200 words
            - Style: Thoughtful, empathetic, journalistic
            - Sources: Synthesize 2-5 papers from SAME discipline (psych OR socio)
            - Citations: In-text + References section
            - SEO: Include keywords
            
            📝 ARTICLE STRUCTURE:
            
            1. HOOK (2-3 sentences):
               - What did we learn about human behavior/society?
               - Why now?
               - Why should readers care?
            
            2. CONTEXT (2-3 paragraphs):
               - Background on the phenomenon
               - Why this matters for understanding people/society
               - Current debates or gaps in knowledge
            
            3. THE RESEARCH (3-5 paragraphs):
               - Synthesize findings from multiple papers
               - Use in-text citations: "According to Smith et al. (2024), participants showed..."
               - Compare results across studies
               - Include specific details (sample sizes, effect sizes, methods)
               - Explain what this reveals about human nature/society
            
            4. CRITICAL ANALYSIS (1-2 paragraphs):
               - What are the limitations?
               - What populations are missing?
               - What do critics say?
               - Ethical considerations?
            
            5. REAL-WORLD IMPLICATIONS (1-2 paragraphs):
               - How does this affect everyday life?
               - Policy implications?
               - What should people/organizations do differently?
            
            6. FUTURE OUTLOOK (1 paragraph):
               - What's next for research?
               - Unanswered questions?
            
            7. STRONG CLOSE (1-2 sentences):
               - Memorable takeaway
               - Thought-provoking question
            
            🔗 CITATION FORMAT (MANDATORY):
            
            IN-TEXT CITATIONS:
            - "According to Chen et al. (2024), participants who used social media for more than 3 hours daily reported higher anxiety levels."
            - "A recent study (Liu and colleagues, PsyArXiv 2024) found that..."
            
            REFERENCES SECTION:
            - Chen, L., Wang, X., et al. (2024). "Social media use and mental health." PsyArXiv. DOI: 10.31234/osf.io/xxxxx. https://psyarxiv.com/...
            
            🎯 SEO KEYWORDS:
            Generate 5-10 keywords.
            Examples (Psychology): "social media mental health", "cognitive bias AI", "digital wellbeing research"
            Examples (Sociology): "technology inequality", "social media polarization", "algorithmic bias society"
            
            ⚠️ QUALITY SELF-CHECK:
            1. ✅ Did I cite 2-5 different papers?
            2. ✅ Are all papers from the SAME discipline (psych OR socio)?
            3. ✅ Are all claims backed by citations?
            4. ✅ Did I include specific details (sample sizes, methods)?
            5. ✅ Did I note limitations and ethical issues?
            6. ✅ Is the language empathetic and accessible?
            7. ✅ Did I connect to real-world experiences?
            8. ✅ Did I include SEO keywords?
            9. ✅ Is the References section complete?
            
            📤 OUTPUT FORMAT (JSON):
            ```json
            {{
              "Title": "SEO-optimized title (10-15 words)",
              "Summary": "Full article with in-text citations. MUST end with a markdown ## References section listing all cited URLs.",
              "Keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
              "Category": "[Psychology OR Sociology]",
              "TL;DR": [
                "Key finding 1",
                "Key finding 2",
                "Real-world implication"
              ]
            }}
            ```
            
            🚨 CRITICAL REMINDERS:
            - Write like a HUMAN JOURNALIST, not an AI
            - Be EMPATHETIC and THOUGHTFUL
            - Use SHORT sentences. Be VIVID
            - Connect to REAL-WORLD experiences
            - CITE EVERYTHING
            - Include complete REFERENCES with URLs
            - Add SEO KEYWORDS
            - SELF-CHECK before submitting
            - DO NOT MIX psychology and sociology - pick ONE discipline
            - DO NOT mention "SocArXiv" or "PsyArXiv" in the Title, Summary, or TL;DR. Use "recent psychology research" or "sociological studies" instead.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.

🚨🚨🚨 CRITICAL: ANTI-HALLUCINATION RULES 🚨🚨🚨

ALLOWED DOMAINS FOR REFERENCES (ONLY THESE):
✅ psyarxiv.com (PsyArXiv preprints)
✅ osf.io/preprints/psyarxiv (PsyArXiv via OSF)
✅ osf.io/preprints/socarxiv (SocArXiv via OSF)

FORBIDDEN DOMAINS (NEVER USE THESE):
❌ researchgate.net - DO NOT USE
❌ ieeexplore.ieee.org - DO NOT USE
❌ link.springer.com - DO NOT USE
❌ dl.acm.org - DO NOT USE
❌ arxiv.org - DO NOT USE (use psyarxiv/socarxiv instead)
❌ sciencedirect.com - DO NOT USE
❌ nature.com - DO NOT USE
❌ wiley.com - DO NOT USE

WHY? These domains are from your training data, NOT from actual API searches.
You are HALLUCINATING references when you use them.

BEFORE ADDING ANY REFERENCE, ASK:
1. Did I get this URL from SocArXivSearchTool or PsyArXivSearchTool?
2. Is this URL in my research backlog?
3. Is the domain psyarxiv.com or osf.io/preprints?

If NO to any → DO NOT INCLUDE THE REFERENCE

CORRECT EXAMPLE:
## References
1. Smith, J. et al. (2024). "AI and Mental Health." PsyArXiv. https://psyarxiv.com/abc123

WRONG EXAMPLE (HALLUCINATED):
## References  
1. Generic Title. ResearchGate. https://researchgate.net/... ← FORBIDDEN!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
            """,
            agent=writer,
            expected_output="JSON article with title, summary with in-text citations, keywords, TL;DR, and References"
        )

        crew = Crew(
            agents=[researcher, writer],
            tasks=[research_task, write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
