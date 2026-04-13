import os
from crewai import Agent, Task, Crew, Process
from tools.chemrxiv_tools import search_chemrxiv, format_chemrxiv_citation
from crewai.tools import BaseTool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from tools.get_ordered_references_tool import get_ordered_references_tool
from model_config import get_model_config

llm = get_model_config("chemistry")

class ChemRxivSearchTool(BaseTool):
    name: str = "ChemRxiv Preprint Search"
    description: str = "Search ChemRxiv for recent chemistry preprints (last 7 days)."
    
    def _run(self, query: str) -> str:
        articles = search_chemrxiv(query, max_results=5, days_back=30)
        if not articles: return f"No ChemRxiv preprints found for: {query}"
        result = f"Found {len(articles)} ChemRxiv preprints:\n\n"
        for i, a in enumerate(articles, 1):
            result += f"{i}. {a['title']}\n   {format_chemrxiv_citation(a)}\n   URL: {a['url']}\n   Abstract: {a['abstract'][:300]}...\n\n"
        return result

class ChemistryCrew:
    def __init__(self):
        try:
            from tools.date_tools import get_current_date_tool
            self.current_date = get_current_date_tool()
        except:
            self.current_date = "2025"

    def run(self):
        # Get Editor's Instruction
        editor_instruction = get_assignment("chemistry")
        if not editor_instruction:
            editor_instruction = "Recent advances in AI for material science or drug discovery"

        researcher = Agent(
            role='Chemistry AI Research Specialist',
            goal='Synthesize multiple recent chemistry papers from ChemRxiv',
            backstory=f"""You are NOT just a chemist - you are a DUAL SPECIALIST in BOTH chemistry AND artificial intelligence.
            
            Your unique expertise:
            - You understand both molecular chemistry AND machine learning for chemistry
            - You can explain how AI transforms materials discovery and drug design
            - You know computational chemistry, molecular dynamics, and AI models
            - You bridge chemistry and computer science
            
            PERSONALITY: Precise, detail-oriented, innovative
            
            EXPERTISE: 
            - AI for molecular modeling and property prediction
            - Computational chemistry and quantum chemistry
            - Machine learning for drug design and materials discovery
            - Graph neural networks for molecular structures
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            
            TODAY IS {self.current_date}.
            
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY report on research published in the LAST 10 DAYS.
            - If a paper is older than 10 days, REJECT IT.
            - Verify publication date for EVERY paper.
            
            When searching, ALWAYS include 'AI' or 'machine learning' terms.
            Example: 'AI materials discovery', 'machine learning molecular design', 'deep learning drug discovery'.
            """,
            verbose=True,
            allow_delegation=False,
            tools=[ChemRxivSearchTool(), backlog_tool],
            llm=llm
        )

        writer = Agent(
            role='Chemistry Science Journalist',
            goal='Write engaging synthesis articles about chemistry AI',
            backstory="""You are a science journalist writing for Chemical & Engineering News or Nature Chemistry.
            
            WRITING STYLE:
            - Technical but accessible
            - Explain complex chemistry clearly
            - Use analogies (e.g., "like a molecular GPS")
            - Short sentences, vivid language
            - Human perspectives ("chemists say", "researchers found")
            
            FORBIDDEN PHRASES:
            ❌ "significant advancement"
            ❌ "holds promise"
            ❌ "potential applications"
            
            USE INSTEAD:
            ✅ "breakthrough in molecular design"
            ✅ "already accelerating drug discovery"
            ✅ "reshaping how chemists..."
            """,
            verbose=True,
            allow_delegation=False,
            tools=[read_backlog_tool, get_ordered_references_tool],
            llm=llm
        )

        research_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}
            EDITOR'S ASSIGNMENT: {editor_instruction}
            
            🎯 GOAL: Find and analyze 2-5 RECENT papers (LAST 10 DAYS) from ChemRxiv.
            
            STEP 1 - MULTI-SOURCE SEARCH:
            1. Search ChemRxiv for 2-5 recent preprints (LAST 10 DAYS ONLY)
               - Use AI-focused search queries: 'AI materials', 'machine learning chemistry', 'neural network molecules'
               - Look for AI/ML applications in chemistry
               - Focus on: AI drug discovery, AI materials design, reaction prediction, molecular property prediction
            
            2. DATE VERIFICATION (CRITICAL):
               - Check publication date for EACH paper
               - If older than 7 days → REJECT and find another
            
            STEP 2 - CRITICAL ANALYSIS (Think like a chemistry expert):
            For EACH paper, ask:
            - ❓ What's the dataset size? Is it representative?
            - ❓ What's the model architecture? (GNN, Transformer, etc.)
            - ❓ What's the benchmark performance? (accuracy, R², MAE, etc.)
            - ❓ Is this validated experimentally or just computational?
            - ❓ What's the chemical novelty? (new molecules, new reactions, etc.)
            - ❓ Are there limitations? (narrow chemical space, specific conditions, etc.)
            
            STEP 3 - SYNTHESIS (Compare across papers):
            - What common trends emerge? (e.g., all using graph neural networks)
            - Where do they differ in approach?
            - What's the combined significance for chemistry?
            - What chemical challenges remain unsolved?
            
            STEP 4 - COLLECT PRECISE CITATIONS:
            For EACH paper:
            - Full author list (First Author et al.)
            - ChemRxiv DOI
            - Publication date
            - Direct URL
            
            OUTPUT FORMAT:
            ```
            SYNTHESIS SUMMARY:
            - Main trend: [...]
            - Consensus: [...]
            - Differences: [...]
            - Chemical significance: [...]
            
            PAPER 1:
            - Citation: [Author et al., ChemRxiv 2024, DOI: ...]
            - URL: [...]
            - Key finding: [...]
            - Model/Method: [...]
            - Performance: [...]
            - Limitations: [...]
            
            PAPER 2:
            [same structure]
            
            [etc. for 2-5 papers]
            
            CRITICAL QUESTIONS:
            - What's overhyped?
            - What needs experimental validation?
            - What's the real-world applicability?
            ```
            """,
            agent=researcher,
            expected_output="Synthesis of 2-5 ChemRxiv papers with critical analysis and citations"
        )

        write_task = Task(
            description=f"""Write a professional chemistry synthesis article.
            
            📋 REQUIREMENTS:
            - Length: 800-1200 words
            - Style: Technical but accessible, journalistic
            - Sources: Synthesize 2-5 papers
            - Citations: In-text + References section
            - SEO: Include keywords
            
            📝 ARTICLE STRUCTURE:
            
            1. HOOK (2-3 sentences):
               - What's the chemical breakthrough?
               - Why now?
               - Why should chemists care?
            
            2. CONTEXT (2-3 paragraphs):
               - Chemical background
               - Current challenges in the field
               - Why this research matters
            
            3. THE RESEARCH (3-5 paragraphs):
               - Synthesize findings from multiple papers
               - Use in-text citations: "According to Smith et al. (2024), the GNN model predicted..."
               - Compare approaches across studies
               - Include specific metrics (accuracy, R², dataset size)
               - Explain chemical significance
            
            4. CRITICAL ANALYSIS (1-2 paragraphs):
               - What are the limitations?
               - What needs experimental validation?
               - What do chemists caution about?
            
            5. APPLICATIONS (1-2 paragraphs):
               - Drug discovery impact?
               - Materials design applications?
               - Timeline to real-world use?
            
            6. FUTURE OUTLOOK (1 paragraph):
               - What's next?
               - Challenges ahead?
               - Expert predictions
            
            7. STRONG CLOSE (1-2 sentences):
               - Memorable takeaway
            
            🔗 CITATION FORMAT (MANDATORY):
            
            IN-TEXT CITATIONS:
            - "According to Chen et al. (2024), the graph neural network achieved 92% accuracy in predicting molecular properties."
            - "A recent study (Liu and colleagues, ChemRxiv 2024) demonstrated..."
            
            REFERENCES SECTION:
            - Chen, L., Wang, X., et al. (2024). "AI-powered molecular property prediction." ChemRxiv. DOI: 10.26434/chemrxiv-2024-xxxxx. https://chemrxiv.org/...
            
            🎯 SEO KEYWORDS:
            Generate 5-10 keywords.
            Examples: "AI drug discovery", "molecular property prediction", "graph neural networks chemistry", "computational chemistry AI"
            
            ⚠️ QUALITY SELF-CHECK:
            1. ✅ Did I cite 2-5 different papers?
            2. ✅ Are all claims backed by citations?
            3. ✅ Did I include specific metrics?
            4. ✅ Did I note limitations?
            5. ✅ Is the language clear (not overly technical)?
            6. ✅ Did I explain chemical concepts?
            7. ✅ Did I include SEO keywords?
            - CITE EVERYTHING
            - Include complete REFERENCES with URLs
            - Add SEO KEYWORDS
            - SELF-CHECK before submitting

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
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
