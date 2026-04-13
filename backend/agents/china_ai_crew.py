import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import archive_search_tool, archive_keyword_tool, check_duplicate_tool
from tools.arxiv_tools import arxiv_tool
from tools.knowledge_graph_tool import KnowledgeGraphTool
from rate_limiter import gemini_rate_limiter
from assignment_manager import get_assignment
from tools.backlog_tool import backlog_tool
from tools.read_backlog_tool import read_backlog_tool
from model_config import get_model_config

llm = get_model_config("china_ai")

# Trusted Chinese AI Sources
CHINA_SOURCE_LIST = [
    # Corporate Research Labs
    "research.tencent.com",                  # Tencent AI Lab
    "damo.alibaba.com",                      # Alibaba DAMO Academy
    "research.baidu.com",                    # Baidu Research
    "huawei.com/en/technology-insights",     # Huawei Research
    "bytedance.com/en/research",             # ByteDance (TikTok) AI
    "deepseek.com",                          # DeepSeek
    "01.ai",                                 # 01.ai (Kai-Fu Lee)
    
    # Tech Media (China)
    "36kr.com",                              # 36Kr (Tech News)
    "jiqizhixin.com",                        # Synced (Machine Heart)
    "scmp.com/tech",                         # South China Morning Post
    
    # Academic
    "air.tsinghua.edu.cn/en",                # Tsinghua Institute for AI Industry Research
]

class ChinaAICrew:
    def __init__(self, topic: str = None, extended_date_range: bool = False):
        """
        Initialize the China AI Crew.
        
        Args:
            topic: The topic to research (optional)
            extended_date_range: If True (when called as tool by grand master), 
                                 allows research from current + previous year.
                                 If False (standalone), restricts to last 5 days.
        """
        self.topic = topic
        self.extended_date_range = extended_date_range
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = "2025"
        
        # Set date restriction based on mode
        if self.extended_date_range:
            self.date_instruction = """
            📅 DATE RANGE (EXTENDED - GRAND MASTER MODE):
            - You may research Chinese AI developments from the CURRENT YEAR and PREVIOUS YEAR
            - Focus on the most significant breakthroughs and strategic moves
            - Prioritize recent news but important historical context is acceptable"""
        else:
            self.date_instruction = """
            🚨 CRITICAL DATE RULE 🚨
            - You must ONLY report on Chinese AI news from the LAST 5 DAYS.
            - If a development is from last month or 2023, REJECT IT.
            - "Recent" means LAST 5 DAYS."""

    def run(self):
        # Get Editor's Instruction
        if self.topic:
            editor_instruction = f"ASSIGNMENT: {self.topic}"
        else:
            editor_instruction = get_assignment("china")

        analyst = Agent(
            role='China AI Specialist',
            goal='Track AI developments in China: companies, research, regulation, competition with strategic depth',
            backstory=f"""You are an expert on the Chinese AI ecosystem.
            You track: Baidu, Tencent, Alibaba, ByteDance, DeepSeek, Huawei, Tsinghua/Peking University.
            You understand the regulatory environment and US-China tech competition.
            
            CRITICAL LANGUAGE RULE:
            - You MUST read sources in both Chinese and English.
            - You MUST WRITE your final report in ENGLISH only.
            - Do not output Chinese characters in the final JSON unless it's a specific name in brackets.
            
            {self.date_instruction}
            
            You MUST use the 'Log Research Step' tool to record every significant finding or action.
            
            TODAY IS {self.current_date}.""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, archive_search_tool, archive_keyword_tool, arxiv_tool, check_duplicate_tool, KnowledgeGraphTool(), backlog_tool, read_backlog_tool],
            llm=llm
        )

        write_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

{editor_instruction}

STEP 1: MANDATORY SOURCE CHECK
1. DUPLICATION CHECK (MANDATORY): Use 'Check for Duplicate Articles' tool with your role ("China AI Specialist") and the topic keywords. If a duplicate is found, STOP and ask Editor for new assignment or pick a different development.
2. You MUST use 'Scrape with Playwright' tool to check at least 3 of these key Chinese sources:
{', '.join(CHINA_SOURCE_LIST)}

STEP 2: RESEARCH & SYNTHESIS
Research and write about AI developments in China from the LAST 5 DAYS.
1. Find significant news from Chinese AI companies or research institutions
   - 🚨 VERIFY DATE: Check the date on the source. If > 5 days old, SKIP.
2. Check archive for related China AI coverage
3. Provide context on the broader China-US AI competition

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
JOURNALISTIC WRITING STYLE (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. SHORT, VARIED SENTENCES
   - Break up long sentences. "Baidu launched a new model. It rivals GPT-4." (not one long sentence)

2. CONCRETE LANGUAGE
   ❌ "significant development" → ✅ "Tencent's AI now powers 500M users"
   ❌ "growing capability" → ✅ "matches Western models for the first time"
   - Use specific adoption numbers, market data, performance metrics

3. HUMAN PERSPECTIVES
   - "Chinese researchers note" / "industry sources say"
   - "Western analysts believe" / "observers in Beijing suggest"
   - "the company claims" / "insiders familiar with"

4. EMOTIONAL CONTEXT
   - "signals China's AI ambitions"
   - "caught Western competitors by surprise"
   - "narrows the US lead"

5. JOURNALISTIC STRUCTURE
   - Hook (what happened in China + why it matters)
   - Technical/business details
   - Geopolitical context
   - US-China competition angle
   - Strong close

6. AVOID AI CLICHÉS
   ❌ "emerging player" / "potential challenger"
   ✅ "now competes directly with" / "already deployed at scale"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 3: MANDATORY REFERENCES SECTION IN ARTICLE TEXT
- The article Summary MUST end with a "## References" section in markdown format.
- List all URLs as a numbered list.
- Example format:
  
  ## References
  1. https://scmp.com/article
  2. https://36kr.com/article

- DO NOT hallucinate URLs. Only use the ones provided by the Analyst.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Format as JSON:
{{
  "Title": "China AI: [Compelling, accurate headline]",
  "Summary": "News brief (200-400 words) ending with ## References section. Use markdown for formatting. Keep it concise and focused on the key development.",
  "Category": "China AI",
  "TL;DR": ["Key development", "Strategic context", "Global impact"]
}}""",
            agent=analyst,
            expected_output="JSON article about China AI in English."
        )

        crew = Crew(
            agents=[analyst],
            tasks=[write_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
