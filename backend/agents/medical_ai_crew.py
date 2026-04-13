"""
Medical AI Crew - Researches and writes about AI applications in healthcare
Searches PubMed and bioRxiv for medical AI research, writes educational articles
"""

import os
from crewai import Agent, Task, Crew
from crewai.tools import BaseTool
from tools.pubmed_tools import search_pubmed, format_pubmed_citation
from tools.medrxiv_tools import search_medrxiv, format_medrxiv_citation
from tools.biorxiv_tools import search_biorxiv, format_biorxiv_citation
from tools.knowledge_graph_tool import KnowledgeGraphTool
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from tools.date_tools import get_current_date_tool
from tools.get_ordered_references_tool import get_ordered_references_tool
from tools.reference_registry import log_reference
from model_config import get_model_config

# PubMed Search Tool (CrewAI wrapper)
class PubMedSearchTool(BaseTool):
    name: str = "PubMed Medical Literature Search"
    description: str = """
    Search PubMed for peer-reviewed medical research (last 10 days).
    Returns titles, abstracts, authors, journal names, and PMIDs for citation.
    Best for: finding review articles, clinical studies, meta-analyses.
    """
    
    def _run(self, query: str) -> str:
        """Search PubMed and return formatted results"""
        articles = search_pubmed(query, max_results=5, review_only=True, days_back=10)
        
        if not articles:
            return f"No PubMed articles found for query: {query} in the last 10 days."
        
        result = f"Found {len(articles)} PubMed review articles (LAST 10 DAYS):\n\n"
        
        for i, article in enumerate(articles, 1):
            result += f"=== Article {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_pubmed_citation(article)}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
            # Register reference
            try:
                log_reference(source="pubmed", url=article['url'], title=article['title'])
            except Exception:
                pass
        
        return result

class BioRxivSearchTool(BaseTool):
    name: str = "bioRxiv Preprint Search"
    description: str = """
    Search bioRxiv for recent medical AI preprints (last 7 days).
    Use this to find cutting-edge, not-yet-peer-reviewed research.
    Returns titles, abstracts, authors, DOIs, and publication dates.
    Best for: latest developments, emerging trends, novel techniques.
    """
    
    def _run(self, query: str) -> str:
        """Search bioRxiv and return formatted results"""
        # User requested strict 10-day window
        articles = search_biorxiv(query, max_results=5, days_back=10)
        
        if not articles:
            return f"No bioRxiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} bioRxiv preprints:\n\n"
        
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_biorxiv_citation(article)}\n"
            result += f"Category: {article['category']}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
            # Register reference
            try:
                log_reference(source="biorxiv", url=article['url'], title=article['title'])
            except Exception:
                pass
        
        return result

# medRxiv Search Tool (CrewAI wrapper)
class MedRxivSearchTool(BaseTool):
    name: str = "medRxiv Preprint Search"
    description: str = """
    Search medRxiv for recent medical AI preprints (last 7 days).
    Use this to find clinical research and health science preprints.
    Returns titles, abstracts, authors, DOIs, and publication dates.
    Best for: clinical trials, epidemiology, public health, patient-focused research.
    """
    
    def _run(self, query: str) -> str:
        """Search medRxiv and return formatted results"""
        # User requested strict 10-day window
        articles = search_medrxiv(query, max_results=5, days_back=10)
        
        if not articles:
            return f"No medRxiv preprints found for query: {query}"
        
        result = f"Found {len(articles)} medRxiv preprints:\n\n"
        
        for i, article in enumerate(articles, 1):
            result += f"=== Preprint {i} ===\n"
            result += f"Title: {article['title']}\n"
            result += f"Citation: {format_medrxiv_citation(article)}\n"
            result += f"Category: {article['category']}\n"
            result += f"Date: {article['date']}\n"
            result += f"URL: {article['url']}\n"
            result += f"Abstract: {article['abstract'][:400]}...\n\n"
            # Register reference
            try:
                log_reference(source="medrxiv", url=article['url'], title=article['title'])
            except Exception:
                pass
        
        return result

class MedicalAICrew:
    def __init__(self, topic: str = None, extended_date_range: bool = False):
        """
        Initialize the Medical AI Crew.
        
        Args:
            topic: The topic to research (optional)
            extended_date_range: If True (when called as tool by grand master), 
                                 allows research from current + previous year.
                                 If False (standalone), restricts to last 10 days.
        """
        self.topic = topic or "Recent advances in AI for medical imaging"
        self.extended_date_range = extended_date_range
        self.llm = get_model_config("medical_ai")
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except:
            from datetime import datetime
            self.current_date = datetime.now().strftime("%Y %B %d")
        
        # Set date restriction based on mode
        if self.extended_date_range:
            self.date_instruction = """
            📅 DATE RANGE (EXTENDED - GRAND MASTER MODE):
            - You may research papers from the CURRENT YEAR and PREVIOUS YEAR
            - Focus on the most significant medical AI breakthroughs
            - Prioritize recent papers but seminal research is acceptable"""
        else:
            self.date_instruction = """
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY research papers published in the LAST 10 DAYS.
            - If a paper is older than 10 days, REJECT IT immediately.
            - "Recent" means LAST 10 DAYS from today's date.
            - Always verify publication dates before using any source."""
    
    def run(self):
        # Medical AI Researcher Agent
        researcher = Agent(
            role="Medical AI Research Specialist",
            goal=f"Research cutting-edge medical AI developments on: {self.topic}",
            backstory=f"""You are NOT just a medical researcher - you are a DUAL SPECIALIST in BOTH medicine AND artificial intelligence.
            
            TODAY IS {self.current_date} (verified from timeanddate.com).
            
            {self.date_instruction}
            
            Your unique expertise:
            - You understand both clinical medicine AND machine learning algorithms
            - You can translate AI research papers into clinical insights
            - You know how AI transforms healthcare delivery and patient outcomes
            - You bridge the gap between computer science and medicine
            
            You specialize in:
            - Finding high-quality research that shows AI's impact on healthcare
            - Identifying real-world clinical applications of AI (not just lab results)
            - Explaining both the medical AND computational aspects
            - Connecting AI breakthroughs to actual patient outcomes
            
            You have deep knowledge of medical AI domains:
            - Medical imaging AI (radiology, pathology, dermatology)
            - Clinical decision support systems
            - AI-powered drug discovery and development
            - NLP for electronic health records
            - Predictive analytics for disease diagnosis
            - Personalized medicine and treatment recommendations
            
            When searching, you ALWAYS include 'AI' or 'artificial intelligence' or 'machine learning' in your queries.
            For example: 'AI medical imaging', 'machine learning drug discovery', 'deep learning radiology'.
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            """,
            tools=[PubMedSearchTool(), BioRxivSearchTool(), MedRxivSearchTool(), KnowledgeGraphTool(), backlog_tool],
            llm=self.llm,
            verbose=True
        )
        
        # Medical Science Writer Agent
        writer = Agent(
            role="Medical Science Journalist",
            goal="Write an engaging, educational article about medical AI with precise citations",
            backstory="""You are a science journalist specializing in medical AI and healthcare technology.
            You write in a journalistic, human-centered style while maintaining scientific rigor.
            
            YOUR WRITING STYLE (MANDATORY):
            
            1. SHORT, RHYTHMIC SENTENCES
               - Break up long sentences
               - Vary sentence length for rhythm
               - One idea per sentence when complex
            
            2. VIVID, CONCRETE LANGUAGE
               - Use metaphors and analogies
               - "AI can spot tumors invisible to the human eye" not "AI demonstrates superior diagnostic capability"
               - "revolutionizing cancer detection" not "advancing oncological diagnostics"
            
            3. EMOTIONAL TONE + NARRATIVE
               - "This could save thousands of lives"
               - "Doctors are cautiously optimistic"
               - "The race to cure cancer just got faster"
            
            4. HUMAN PERSPECTIVES
               - "Radiologists say..."
               - "Patients report..."
               - "Researchers found that..."
               - "Clinicians expect..."
            
            5. JOURNALISTIC STRUCTURE
               a) HOOK (2-3 sentences): What happened? Why now? Why should readers care?
               b) CONTEXT (2-3 paragraphs): Medical background, current challenges
               c) THE RESEARCH (3-4 paragraphs): Key findings with citations
               d) CLINICAL IMPACT (1-2 paragraphs): How this helps patients/doctors
               e) FUTURE OUTLOOK (1 paragraph): What's next? Challenges ahead?
               f) STRONG CLOSE (1-2 sentences): Memorable takeaway
            
            6. REFERENCES (STRICT REQUIREMENT - NO HALLUCINATION ALLOWED)
               - FIRST: Call 'Get Ordered References' tool to get verified URLs
               - Use ONLY the URLs returned by the tool
               - Format: [Title](URL) - use the actual URL, not made-up citations
               - NEVER invent author names like "Chen et al." or "Smith et al."
               - NEVER make up years, PMIDs, or DOIs
               - If no verified URLs available, write: "Sources: See research backlog"
            
            FORBIDDEN PHRASES (too AI-like):
            - "significant advancement"
            - "notable achievement"  
            - "holds promise"
            - "potential applications"
            - "may contribute to"
            
            USE INSTEAD:
            - "breakthrough"
            - "game-changer"
            - "already helping patients"
            - "reshaping how doctors..."
            - "experts confirm"
            """,
            tools=[read_backlog_tool, get_ordered_references_tool],
            llm=self.llm,
            verbose=True
        )
        
        # Research Task
        research_task = Task(
            description=f"""
            YOUR MISSION: Research {self.topic} using PubMed and bioRxiv.
            
            STEP 1 - SEARCH STRATEGY:
            1. Search PubMed for 2-3 peer-reviewed articles (LAST 10 DAYS)
               - Use AI-focused search terms
               - Prioratize review articles and clinical studies
               
            2. Search bioRxiv/medRxiv for 1-2 cutting-edge preprints (LAST 10 DAYS)
               - Find latest developments
               - Identify emerging trends
            
            3. Use KnowledgeGraphTool to organize findings:
               - Add nodes for key papers and concepts
               - Link papers to related concepts
               - Build a knowledge graph of research connections
            
            STEP 2 - CRITICAL ANALYSIS:
            For EACH paper:
            - Sample size and statistical significance
            - Methodology rigor
            - Potential conflicts of interest
            - Limitations
            - Comparison to existing methods
            - Clinical validation status
            
            STEP 3 - SYNTHESIS:
            - Consensus across papers
            - Contradictions or controversies
            - Combined clinical significance
            
            STEP 4 - CITATIONS:
            Collect for each paper:
            - Full author list
            - Journal name and year
            - PMID or DOI
            - Direct URL
            
            OUTPUT: Synthesis summary with citations and knowledge graph.
            """,
            agent=researcher,
            expected_output="Research synthesis with citations and knowledge graph of connections"
        )
        
        # Writing Task
        writing_task = Task(
            description="""
            Write a professional, journalistic article synthesizing the researched medical AI papers.
            
            REQUIREMENTS:
            - Length: 800-1200 words
            - Style: Journalistic, engaging, human-centered (see backstory)
            - Sources: Synthesize findings from 2-5 papers
            - Citations: In-text citations + References section
            - SEO: Include keywords
            
            ARTICLE STRUCTURE:
            
            1. HOOK (2-3 sentences):
               - What's the breakthrough?
               - Why now?
               - Why should readers care?
            
            2. CONTEXT (2-3 paragraphs):
               - Medical background
               - Current challenges
               - Why this research matters
            
            3. THE RESEARCH (3-5 paragraphs):
               - Synthesize findings from multiple papers
               - Use in-text citations: "According to Smith et al. (2024), AI achieved 95% accuracy..."
               - Compare results across studies
               - Note consensus and contradictions
               - Include specific metrics (accuracy, sensitivity, sample size)
            
            4. CRITICAL ANALYSIS (1-2 paragraphs):
               - What are the limitations?
               - What's missing from the research?
               - What do experts caution about?
            
            5. CLINICAL IMPACT (1-2 paragraphs):
               - How does this help patients/doctors?
               - Real-world applications
               - Timeline to clinical use
            
            6. FUTURE OUTLOOK (1 paragraph):
               - What's next?
               - Challenges ahead?
               - Expert predictions
            
            7. STRONG CLOSE (1-2 sentences):
               - Memorable takeaway
               - Call to action or thought-provoking question
            
            CITATION FORMAT (MANDATORY - NO HALLUCINATION):
            
            STEP 1: Call 'Get Ordered References' tool to retrieve verified URLs
            
            IN-TEXT CITATIONS (within the article):
            - "According to recent research, the AI model achieved 95% accuracy [Source](actual-url)"
            - "A recent study found that... [Read more](actual-url-from-tool)"
            - Do NOT invent author names like "Chen et al." or "Smith et al."
            
            REFERENCES SECTION (at the end):
            - Use ONLY URLs returned by the Get Ordered References tool
            - Format: [Paper Title](https://actual-url-from-research)
            - Example: [AI-powered lung cancer detection](https://pubmed.ncbi.nlm.nih.gov/12345678)
            
            SEO KEYWORDS:
            Generate 5-10 relevant keywords based on the article content.
            Examples: "AI medical imaging", "lung cancer detection", "deep learning radiology", "clinical AI validation"
            
            QUALITY SELF-CHECK (before submitting):
            1. Did I cite 2-5 different papers?
            2. Are all claims backed by citations?
            3. Did I include specific metrics (%, sample size, etc.)?
            4. Did I note limitations and controversies?
            5. Is the language vivid and journalistic (not academic)?
            6. Are there human perspectives ("doctors say", "patients report")?
            7. Did I include SEO keywords?
            8. Is the References section complete with URLs?
            
            ⚠️⚠️⚠️ CRITICAL - REFERENCES SECTION IS MANDATORY ⚠️⚠️⚠️
            
            YOUR ARTICLE WILL BE REJECTED IF IT DOES NOT END WITH:
            
            ## References
            1. [Author et al., 2024](https://actual-url-from-backlog)
            2. [Another Author, 2024](https://another-real-url)
            
            Use ONLY URLs from the backlog. The ## References heading is REQUIRED.
            
            OUTPUT FORMAT (JSON):
            ```json
            {
                "Title": "Engaging SEO title",
                "Summary": "Article text here...\n\n## References\n1. [Citation](URL)\n2. [Citation](URL)",
                "Keywords": ["keyword1", "keyword2"],
                "Category": "Medical Science",
                "TL;DR": ["Finding 1", "Finding 2", "Impact"]
            }
            ```
            
            FINAL CHECK: Does your Summary field END with ## References and actual URLs? If not, add them now.
            """,
            agent=writer,
            expected_output="JSON with Summary that ENDS with ## References section containing real URLs"
        )

        
        # Create and run crew
        crew = Crew(
            agents=[researcher, writer],
            tasks=[research_task, writing_task],
            verbose=True
        )
        
        result = crew.kickoff()
        return result

# Test function
if __name__ == "__main__":
    print("Testing Medical AI Crew")
    print("=" * 80)
    
    crew = MedicalAICrew(topic="AI in medical imaging for cancer detection")
    result = crew.run()
    
    print("\n" + "=" * 80)
    print("RESULT:")
    print(result)
