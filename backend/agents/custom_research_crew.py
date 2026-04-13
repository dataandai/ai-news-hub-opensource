"""
CustomResearchCrew - Premium User Research Agent

Refactored to follow medical_ai_crew pattern:
- 2 agents: Researcher + Writer
- Agent-as-tool delegation to specialized crews
- Proper backlog handling (log + read)
- JSON output format
"""

import logging
from datetime import datetime
from crewai import Agent, Task, Crew, Process
from crewai.tools import BaseTool
from typing import Optional

# Tools
from tools.search_tools import search_tool
from tools.arxiv_tools import arxiv_tool
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from tools.date_tools import get_current_date_tool
from tools.knowledge_graph_tool import KnowledgeGraphTool

from tools.get_ordered_references_tool import get_ordered_references_tool

# Agent delegation tools
from tools.agent_tools import (
    china_ai_research_tool,
    business_research_tool,
    science_research_tool,
    coding_research_tool,
    medical_ai_research_tool
)

from model_config import get_model_config

logger = logging.getLogger(__name__)


class CustomResearchCrew:
    """
    Premium user research crew - generates in-depth articles on custom topics.
    
    Architecture (medical_ai_crew pattern):
    - Researcher: Uses search, arxiv, backlog (log), and agent delegation tools
    - Writer: Uses read_backlog to get sources, outputs JSON
    
    Agent delegation allows leveraging specialized crews:
    - ChinaAIResearchTool: Chinese AI topics
    - BusinessResearchTool: Market/business topics
    - ScienceResearchTool: Scientific/academic topics
    - CodingResearchTool: Developer/coding topics
    - MedicalAIResearchTool: Healthcare AI topics
    """
    
    def __init__(
        self,
        topic: str,
        description: str = None,
        user_tier: str = "premium"
    ):
        self.topic = topic
        self.description = description or "Comprehensive research and analysis"
        self.user_tier = user_tier
        self.llm = get_model_config("custom_research")
        
        try:
            self.current_date = get_current_date_tool()
            logger.info(f"📅 Current date: {self.current_date}")
        except:
            self.current_date = datetime.now().strftime("%Y %B %d")
    
    def run(self) -> dict:
        """Execute the research crew and generate the article."""
        logger.info(f"🚀 Starting CustomResearchCrew for: {self.topic}")
        
        # Research tools - includes direct tools + agent delegation
        research_tools = [
            search_tool,              # Web search (DuckDuckGo)
            arxiv_tool,               # Academic papers
            backlog_tool,             # Log research findings
            KnowledgeGraphTool(),     # Build knowledge graph
            # Agent delegation tools
            china_ai_research_tool,
            business_research_tool,
            science_research_tool,
            coding_research_tool,
            medical_ai_research_tool,
        ]
        
        # Create agents
        researcher = self._create_researcher(research_tools)
        writer = self._create_writer()
        
        # Create tasks
        research_task = self._create_research_task(researcher)
        writing_task = self._create_writing_task(writer, research_task)
        
        # Assemble crew
        crew = Crew(
            agents=[researcher, writer],
            tasks=[research_task, writing_task],
            process=Process.sequential,
            verbose=True
        )
        
        try:
            result = crew.kickoff()
            return self._parse_result(result)
        except Exception as e:
            logger.error(f"❌ CustomResearchCrew failed: {e}")
            import traceback
            traceback.print_exc()
            return {
                "title": f"Research: {self.topic}",
                "content": f"Research generation failed: {str(e)}",
                "summary": "Failed to generate content",
                "word_count": 0,
                "error": str(e)
            }
    
    def _create_researcher(self, tools: list) -> Agent:
        """Create the research agent with all tools including agent delegation."""
        return Agent(
            role="Senior Research Specialist",
            goal=f"Research comprehensively on: {self.topic} - gather AT LEAST 8-10 distinct sources",
            backstory=f"""You are a senior research specialist with expertise in AI and technology.
            
            TODAY IS {self.current_date}.
            
            🚨 CRITICAL REQUIREMENTS 🚨
            - ONLY research papers/articles from the LAST 10 DAYS
            - You MUST find AT LEAST 8-10 DIFFERENT sources
            - Cover MULTIPLE PERSPECTIVES on the topic
            
            ════════════════════════════════════════════════════════════════
            MULTI-QUERY RESEARCH STRATEGY
            ════════════════════════════════════════════════════════════════
            
            For topic: "{self.topic}"
            
            You MUST search using MULTIPLE keyword combinations:
            
            1. **Direct topic search**: "{self.topic}"
            2. **Technical aspects**: "{self.topic} architecture" OR "{self.topic} implementation" 
            3. **Industry applications**: "{self.topic} use cases" OR "{self.topic} enterprise"
            4. **Research papers**: "{self.topic} paper 2024" OR "{self.topic} arxiv"
            5. **Expert opinions**: "{self.topic} experts say" OR "{self.topic} analysis"
            6. **Comparisons**: "{self.topic} vs" OR "{self.topic} comparison"
            7. **Future trends**: "{self.topic} future" OR "{self.topic} 2025 predictions"
            
            ════════════════════════════════════════════════════════════════
            YOUR RESEARCH TOOLKIT
            ════════════════════════════════════════════════════════════════
            
            📚 DIRECT RESEARCH TOOLS:
            1. **Search the web** - Use with MULTIPLE different queries (min. 5 searches)
            2. **Search arXiv** - Academic papers (min. 2-3 searches)
            3. **Log Research Step** - MANDATORY: Log EVERY finding with URL
            4. **KnowledgeGraphTool** - Build connections between concepts
            
            🤖 SPECIALIST DELEGATION (use when topic matches):
            5. **Research China AI Developments** - Chinese AI, DeepSeek, Baidu
            6. **Research Business & Markets** - Investments, acquisitions
            7. **Research Scientific Papers** - Deep technical research
            8. **Research Coding & Developer Tools** - AI coding tools
            9. **Research Medical AI** - Healthcare AI
            
            ════════════════════════════════════════════════════════════════
            RESEARCH PROCESS
            ════════════════════════════════════════════════════════════════
            
            STEP 1: Create 5-7 different keyword queries for the topic
            
            STEP 2: Execute searches with EACH query
                    - Run at least 5 web searches with different keywords
                    - Run at least 2 arXiv searches
            
            STEP 3: Log EVERY relevant finding (MINIMUM 8-10 sources)
                    - action='READ_ARTICLE'
                    - description='Title and key finding'
                    - source_url='https://...'
            
            STEP 4: Delegate to specialists if topic warrants
            
            STEP 5: Build Knowledge Graph of connections
            
            STEP 6: Compile synthesis covering:
                    - Technical aspects
                    - Industry applications
                    - Expert perspectives
                    - Future implications
            
            ════════════════════════════════════════════════════════════════
            🚨 MINIMUM REQUIREMENTS 🚨
            ════════════════════════════════════════════════════════════════
            
            ❗ AT LEAST 8-10 different sources logged in backlog
            ❗ Sources from multiple domains (arxiv, tech news, company blogs)
            ❗ Coverage of multiple perspectives (pros, cons, technical, business)
            
            Do NOT include raw backlog data in your output.
            The Writer will read the backlog directly.
            """,
            tools=tools,
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_writer(self) -> Agent:
        """Create the writer agent with read_backlog access."""
        return Agent(
            role="Senior AI Journalist",
            goal=f"Write a publication-quality article on: {self.topic}",
            backstory="""You are a senior journalist at The Atlantic and Wired.
            You write engaging, in-depth articles that combine rigorous research
            with compelling narratives.
            
            YOUR WRITING STYLE:
            - Short, punchy sentences mixed with longer analytical ones
            - Concrete examples and vivid analogies
            - Expert quotes and data-driven insights
            - Journalistic structure: Hook → Context → Analysis → Implications
            
            FORBIDDEN PHRASES (too AI-like):
            ❌ "In today's rapidly evolving..."
            ❌ "It's important to note..."
            ❌ "At the end of the day..."
            ❌ "Game-changing" / "Revolutionary"
            
            USE INSTEAD:
            ✅ Specific data and examples
            ✅ "Researchers found..." / "Experts say..."
            ✅ Direct, concrete language
            
            CRITICAL: You have access to 'Read Research Backlog' tool.
            You MUST use it to get the exact sources and URLs for citations.
            """,
            tools=[read_backlog_tool, get_ordered_references_tool],
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_research_task(self, researcher: Agent) -> Task:
        """Create the research task."""
        return Task(
            description=f"""Research the topic: "{self.topic}"
            
            User's specific focus: {self.description}
            
            STEP 1: Analyze if specialist delegation is needed
            STEP 2: Execute research using appropriate tools
            STEP 3: Log ALL findings using 'Log Research Step' tool
            STEP 4: Build knowledge graph of connections
            STEP 5: Synthesize findings (summary only, not raw data)
            
            Remember: The Writer will read the backlog directly.
            Your output should be a synthesis, NOT raw backlog data.
            """,
            expected_output="""Research synthesis including:
            - Key findings and insights
            - Data points and statistics
            - Expert perspectives discovered
            - Connections between concepts
            (Sources are logged in backlog for Writer to access)""",
            agent=researcher
        )
    
    def _create_writing_task(self, writer: Agent, research_task: Task) -> Task:
        """Create the writing task with JSON output format."""
        return Task(
            description=f"""Write an in-depth REVIEW article on: "{self.topic}"
            
            ════════════════════════════════════════════════════════════════
            🚨 STEP 1: VERIFICATION (BEFORE WRITING) 🚨
            ════════════════════════════════════════════════════════════════
            
            BEFORE writing ANY article content, you MUST:
            
            1. Use the 'Read Research Backlog' tool to understand the research context
            2. Use the 'Get Ordered References' tool to retrieve VERIFIED URLs
               - These are the ONLY URLs you are allowed to cite
               - They are pre-filtered and prioritized (max 20)
            3. Note each source's title and key findings
            4. Count how many verified sources you have (minimum 6-8 required)
            
            ⚠️ DO NOT proceed to writing until you have retrieved verified references!
            
            ════════════════════════════════════════════════════════════════
            🚫 ANTI-HALLUCINATION RULES (CRITICAL) 🚫
            ════════════════════════════════════════════════════════════════
            
            ❌ NEVER invent or hallucinate URLs
            ❌ NEVER create inline [text](url) links in the article body
            ❌ NEVER use fake arxiv.org, doi.org, or company blog URLs
            
            ✅ Use simple text references: "according to NVIDIA's research blog"
            ✅ Use simple text references: "as reported in IBM's latest findings"
            ✅ Use simple text references: "a recent arXiv paper shows"
            ✅ Put ALL actual URLs in the ## Sources section at the END only
            
            ════════════════════════════════════════════════════════════════
            STEP 2: WRITE THE IN-DEPTH REVIEW (3000-4000 words)
            ════════════════════════════════════════════════════════════════
            
            📐 LENGTH: 3000-4000 words (5-6 pages)
            
            📚 CITATION STYLE IN TEXT:
               ✅ "According to research from NVIDIA, the new architecture..."
               ✅ "IBM's research team demonstrated that..."
               ✅ "A recent paper on arXiv shows..."
               ❌ DO NOT use [inline](links) in the text body
            
            📝 STRUCTURE (START IMMEDIATELY WITH HEADLINE):
            # Your Compelling Headline
            
            [Hook - 2-3 sentences, why this matters now]
            
            ## Background
            [300-400 words - setting the stage]
            
            ## Technical Analysis  
            [800-1000 words - how it works]
            
            ## Industry Applications
            [600-800 words - real-world use cases]
            
            ## Expert Perspectives
            [400-500 words - what experts say]
            
            ## Limitations and Challenges
            [400-500 words - critical analysis]
            
            ## Future Outlook
            [300-400 words - where this is heading]
            
            ## Key Takeaways
            - Takeaway 1
            - Takeaway 2
            - Takeaway 3
            
            ## Sources
            1. Title of source 1 - https://real.url.from.backlog
            2. Title of source 2 - https://arxiv.org/abs/xxxx
            3. Title of source 3 - https://real.url.from.backlog
            ...
            
            ════════════════════════════════════════════════════════════════
            STEP 3: OUTPUT AS JSON
            ════════════════════════════════════════════════════════════════
            
            ```json
            {{
                "Title": "Your compelling headline",
                "Summary": "# Headline\\n\\n[Article body WITHOUT inline links]\\n\\n## Sources\\n1. Source title - URL\\n2. Source title - URL\\n...",
                "Category": "AI Technology",
                "Keywords": ["keyword1", "keyword2", "keyword3"],
                "TL;DR": ["Key insight 1", "Key insight 2", "Key insight 3"]
            }}
            ```
            
            ════════════════════════════════════════════════════════════════
            ⚠️ FINAL QUALITY CHECK
            ════════════════════════════════════════════════════════════════
            
            ✅ Article STARTS immediately with # Headline (no blank pages!)
            ✅ NO inline [links](urls) in article body
            ✅ Sources section is a NUMBERED LIST at the END
            ✅ All URLs in Sources are from the backlog
            ✅ 3000-4000 words total
            
            YOUR OUTPUT = PURE JSON. NOTHING ELSE.
            """,
            expected_output="""JSON object with:
            - Title: Compelling SEO headline
            - Summary: Full article starting with # Headline, NO inline links, ## Sources as numbered list at end
            - Keywords: 3-5 keywords
            - TL;DR: 3-4 key insights""",
            agent=writer,
            context=[research_task]
        )
    
    def _parse_result(self, result) -> dict:
        """Parse the crew result, handling JSON output."""
        import json
        import re
        
        result_text = str(result)
        logger.info(f"📝 Raw result length: {len(result_text)} chars")
        
        # Try to parse JSON from output
        parsed_json = None
        try:
            # Look for JSON in markdown code block
            json_match = re.search(r'```json\s*([\s\S]*?)\s*```', result_text)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find raw JSON object
                json_match = re.search(r'\{[\s\S]*"Title"[\s\S]*"Summary"[\s\S]*\}', result_text)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    json_str = None
            
            if json_str:
                parsed_json = json.loads(json_str)
                logger.info("✅ Successfully parsed JSON output")
        except (json.JSONDecodeError, Exception) as e:
            logger.warning(f"⚠️ Could not parse JSON: {e}")
            parsed_json = None
        
        # Extract from JSON or fallback to text parsing
        if parsed_json:
            title = parsed_json.get("Title", self.topic)
            content = parsed_json.get("Summary", result_text)
            tldr = parsed_json.get("TL;DR", [])
            keywords = parsed_json.get("Keywords", [])
            
            if isinstance(tldr, list):
                tldr = [str(item) for item in tldr[:4]]
            else:
                tldr = []
        else:
            # Fallback: use raw text
            title = self.topic
            content = result_text
            tldr = []
            keywords = []
        
        # Clean content (remove any remaining artifacts)
        content = self._clean_content(content)
        
        word_count = len(content.split())
        logger.info(f"✅ CustomResearchCrew completed: {word_count} words")
        
        return {
            "title": title,
            "content": content,
            "summary": content[:500] + "..." if len(content) > 500 else content,
            "word_count": word_count,
            "tldr": tldr,
            "keywords": keywords,
            "topic": self.topic,
            "generated_at": datetime.now().isoformat()
        }
    
    def _clean_content(self, content: str) -> str:
        """Remove any remaining CrewAI artifacts from content."""
        import re
        
        if not content:
            return content
        
        # Remove common artifacts
        patterns = [
            r'^Final Answer[:\s]*',
            r'The final answer is[^.]*\.?\s*',
            r'Thought:\s*.*?(?=\n\n|\n[A-Z#]|\Z)',
            r"I will now.*?(?=\n|\Z)",
            r"\{'action':\s*'research_backlog_entry'[^}]+\}",
            r'[□✓✗❌✅]',
        ]
        
        for pattern in patterns:
            content = re.sub(pattern, '', content, flags=re.IGNORECASE | re.DOTALL)
        
        return content.strip()


# CLI interface for testing
if __name__ == "__main__":
    import sys
    
    topic = sys.argv[1] if len(sys.argv) > 1 else "The future of AI agents"
    description = sys.argv[2] if len(sys.argv) > 2 else None
    
    print(f"🚀 Testing CustomResearchCrew with topic: {topic}")
    
    crew = CustomResearchCrew(topic=topic, description=description)
    result = crew.run()
    
    print("\n" + "="*60)
    print(f"📰 Title: {result['title']}")
    print(f"📊 Word Count: {result['word_count']}")
    print("="*60)
    print(result['content'][:1000] + "...")
