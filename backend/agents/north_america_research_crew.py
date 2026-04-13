import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.knowledge_graph_tool import KnowledgeGraphTool
from rate_limiter import gemini_rate_limiter
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from tools.get_ordered_references_tool import get_ordered_references_tool
from model_config import get_model_config

llm = get_model_config("north_america")

# Priority North American AI Research Sources
NORTH_AMERICAN_AI_SOURCES = [
    # Individual Researchers
    "karpathy.github.io",  # Andrej Karpathy
    "andrewng.org",  # Andrew Ng
    "yann.lecun.com",  # Yann LeCun
    
    # Major AI Labs - USA
    "openai.com/blog",  # OpenAI Blog
    "openai.com/research",  # OpenAI Research
    "anthropic.com/news",  # Anthropic News
    "ai.meta.com/blog",  # Meta AI (FAIR)
    "deepmind.google/discover/blog",  # Google DeepMind
    "microsoft.com/en-us/research/blog",  # Microsoft Research
    "blogs.nvidia.com/blog/category/deep-learning",  # NVIDIA
    "stability.ai/news",  # Stability AI
    
    # Universities - USA
    "hai.stanford.edu/news",  # Stanford HAI
    "csail.mit.edu/news",  # MIT CSAIL
    "bair.berkeley.edu/blog",  # Berkeley AI Research
    "ai.cs.cmu.edu",  # CMU AI
    
    # Canada
    "vectorinstitute.ai/updates",  # Vector Institute Toronto
    "mila.quebec/en/news",  # Mila Quebec (Bengio)
    "cifar.ca/ai",  # CIFAR
    "amii.ca/latest",  # Alberta Machine Intelligence
    "cohere.com/blog",  # Cohere (Canadian LLM)
    
    # Startups
    "huggingface.co/blog",  # Hugging Face
    "adept.ai/blog",  # Adept AI
    
    # Aggregators
    "paperswithcode.com",  # Papers with Code
]

class NorthAmericaResearchCrew:
    def __init__(self):
        # Get current date
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except Exception as e:
            print(f"❌ Failed to fetch date: {e}")
            from datetime import datetime
            self.current_date = datetime.now().strftime("%Y %B %d")

    def run(self):
        # Agent: Research Scout
        scout = Agent(
            role='North American AI Research Scout',
            goal='Monitor cutting-edge AI research from top US/Canadian labs and researchers with strategic depth',
            backstory=f"""You are an elite AI research scout tracking the North American ecosystem.
            TODAY IS {self.current_date}.
            
            You monitor:
            - Leading researchers (Karpathy, Ng, LeCun, Hinton, Bengio)
            - Top labs (OpenAI, Anthropic, DeepMind, Meta AI, Microsoft Research)
            - Elite universities (Stanford, MIT, Berkeley, CMU, Toronto, Mila)
            - Canadian AI powerhouses (Vector, Mila, Cohere)
            
            You have deep technical knowledge and can identify truly significant advances.
            You look for: novel architectures, SOTA results, open source releases, major papers.
            
            CRITICAL: Use scrape_tool to check actual blog posts and announcements.
            
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY report on research from the LAST 5 DAYS.
            - If a blog post is from last month or 2023, REJECT IT.
            - "Recent" means LAST 5 DAYS.
            
            - "Recent" means LAST 5 DAYS.
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            
            Focus on developments from the current week.""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, KnowledgeGraphTool(), backlog_tool, read_backlog_tool],
            llm=llm
        )

        # Agent: Research Journalist
        writer = Agent(
            role='AI Research Journalist',
            goal='Write authoritative articles about breakthrough AI research',
            backstory="""You write for Nature, Science, and MIT Technology Review.
            You excel at explaining complex research to technical audiences.
            You always cite papers, include arXiv links, and quote researchers directly.
            Your writing balances technical depth with clarity.""",
            verbose=True,
            allow_delegation=False,
            tools=[read_backlog_tool, get_ordered_references_tool],
            llm=llm
        )

        # Task 1: Research
        research_task = Task(
            description=f"""TODAY'S VERIFIED DATE: {self.current_date}

YOU MUST USE PLAYWRIGHT TOOL. DO NOT MAKE UP INFORMATION.

Step 1: Use 'Scrape with Playwright' tool to check these priority sources for posts from the LAST 5 DAYS:
- 🚨 VERIFY DATE: If > 5 days old, SKIP.

**Top Priority (check first):**
{chr(10).join(['- ' + source for source in NORTH_AMERICAN_AI_SOURCES[:10]])}

**Secondary Priority:**
{chr(10).join(['- ' + source for source in NORTH_AMERICAN_AI_SOURCES[10:]])}

Step 2: For each source that has recent content, extract:
- Blog post title and publication date
- Key research contribution or announcement
- ArXiv paper links (if mentioned)
- Model names, benchmark results, or technical specs
- Researcher quotes or key findings
- GitHub repository links (if available)
- Direct URL to the blog post

Step 3: Use search_tool for additional verification:
- "OpenAI research {self.current_date}"
- "Anthropic Claude update {self.current_date}"
- "Meta AI LLaMA {self.current_date}"
- "Andrej Karpathy {self.current_date}"
- "Stanford HAI {self.current_date}"

Step 4: Select 3-4 most significant developments based on:
- Technical novelty (new architecture, training method)
- Performance (SOTA benchmarks)
- Open source impact (model/code release)
- Research from top-tier researchers
- Papers accepted to NeurIPS/ICML/ICLR

CRITICAL REQUIREMENTS:
- Only return information found via playwright_tool
- Include exact blog post URLs
- Note publication dates
- Extract specific numbers (parameters, scores, etc.)
- DO NOT invent paper titles, models, or results
- If a blog post exists, quote from it directly

Focus on:
1. Paper releases (especially with code)
2. Model releases (GPT-X, Claude, LLaMA updates)
3. Novel techniques or architectures
4. Benchmark-breaking results
5. Open source contributions""",
            agent=scout,
            expected_output="""List of 3-4 VERIFIED research developments with:
- Exact blog post titles
- Publication dates
- ArXiv/paper links
- Technical details (model size, benchmarks)
- Actual blog post URLs
- Researcher names/affiliations"""
        )

        # Task 2: Write
        write_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

CRITICAL: Use ONLY information from the research task.
DO NOT add papers, models, or results not found in research.

Write an article titled "Latest from North American AI Research" covering multiple developments.

Structure:
1. Lead: Introduce the most significant finding
2. Section per development: Research details, methodology, results
3. Technical context: How this advances the field
4. Practical implications: Real-world applications

For each development include:
- Exact paper/model name
- Researcher names and affiliations
- Specific benchmark results or innovations
- ArXiv link or GitHub repo
- Direct quotes from blog posts
- The actual lab/university

Format as JSON:
{{
  "Title": "Latest from North American AI Research: [Main finding from research]",
  "Summary": "News brief (200-400 words) covering 1-2 key developments.
  
  [Development 1: Paper/model name, researchers, key finding]
  
  [Development 2 (optional): Technical contribution, results]
  
  Use ONLY facts from research. Include exact arxiv IDs and benchmark scores. MUST end with ## References section.",
  "Category": "Research",
  "TL;DR": [
    "Specific finding from research paper 1",
    "Specific result from development 2",
    "Specific innovation from development 3"
  ],
  
  "ImageSuggestion": "Research visualization (architecture diagram, benchmark chart, or logos of institutions mentioned)"
}}

STEP 3: MANDATORY REFERENCES SECTION IN ARTICLE TEXT
- The article Summary MUST end with a "## References" section in markdown format.
- List all URLs as a numbered list.
- Example format:
  
  ## References
  1. https://openai.com/blog/article
  2. https://arxiv.org/abs/2024.12345

- DO NOT hallucinate URLs. Only use the ones provided by the Scout.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Writing guidelines:
- Technical but accessible
- Cite papers with arXiv IDs
- Include researcher affiliations
- Explain significance
- Link to all sources

If research found fewer than 3 developments, write about what was found using ONLY verified data.""",
            agent=writer,
            expected_output="JSON article about North American AI research using ONLY verified sources with exact URLs."
        )

        crew = Crew(
            agents=[scout, writer],
            tasks=[research_task, write_task],
            verbose=True,
            process=Process.sequential
        )

        # Wait for rate limiter
        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
