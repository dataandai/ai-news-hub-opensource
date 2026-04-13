import os
import json
from datetime import datetime
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.playwright_tools import playwright_tool
from tools.date_tools import get_current_date_tool
from tools.db_tools import archive_search_tool
from tools.arxiv_tools import arxiv_tool
from tools.scientific_tools import (
    pubmed_tool, medrxiv_tool, biorxiv_tool,
    chemrxiv_tool, socarxiv_tool, psyarxiv_tool
)
from rate_limiter import gemini_rate_limiter
from assignment_manager import save_assignments
from model_config import get_model_config

llm = get_model_config("editor")

# The Editor's Trusted Source List (Verified URLs - Dec 2024)
EDITOR_SOURCE_LIST = [
    # ═══════════════════════════════════════════════════════════════
    # PRIMARY AI LAB BLOGS (Verified Working)
    # ═══════════════════════════════════════════════════════════════

    "anthropic.com/research",                # Anthropic research (works better than /news)
    "deepmind.google/discover/blog",         # DeepMind research
    "blog.research.google",                  # Google Research Blog (has RSS!)
    "stability.ai/news",                     # Stability AI
    "huggingface.co/blog",                   # Hugging Face Blog
    "huggingface.co/papers",                 # Latest Papers on HF
    "cohere.com/blog",                       # Cohere
    "inflection.ai/blog",                    # Inflection AI
    "adept.ai/blog",                         # Adept AI
    
    # ═══════════════════════════════════════════════════════════════
    # MAJOR TECH COMPANY RESEARCH
    # ═══════════════════════════════════════════════════════════════
    "microsoft.com/en-us/research/blog",     # Microsoft Research
    "research.nvidia.com",                   # NVIDIA Research
    "aws.amazon.com/blogs/machine-learning", # AWS ML Blog
    
    # ═══════════════════════════════════════════════════════════════
    # CHINESE AI (Verified Accessible)
    # ═══════════════════════════════════════════════════════════════
    "deepseek.com",                          # DeepSeek (reliable Chinese source)
    "damo.alibaba.com",                      # Alibaba DAMO Academy
    "huawei.com/en/technology-insights",     # Huawei Research
    "bytedance.com/en/blog",                 # ByteDance (updated path)
    
    # ═══════════════════════════════════════════════════════════════
    # ACADEMIC & RESEARCH HUBS (RSS Available!)
    # ═══════════════════════════════════════════════════════════════
    "arxiv.org/list/cs.AI/recent",           # arXiv AI
    "arxiv.org/list/cs.LG/recent",           # arXiv Machine Learning
    "arxiv.org/list/cs.CL/recent",           # arXiv Computation & Language
    "mila.quebec/en/news",                   # MILA Quebec AI Institute
    
    # ═══════════════════════════════════════════════════════════════
    # NEWS AGENCIES (Verified Open Access)
    # ═══════════════════════════════════════════════════════════════
    "apnews.com/hub/artificial-intelligence", # AP News
    "reuters.com/technology/artificial-intelligence", # Reuters
    
    # ═══════════════════════════════════════════════════════════════
    # TECH MEDIA & ANALYSIS (Many with RSS!)
    # ═══════════════════════════════════════════════════════════════
    "techcrunch.com/category/artificial-intelligence", # TechCrunch AI (has RSS!)
    "theverge.com/ai-artificial-intelligence", # The Verge AI
    "arstechnica.com/ai",                    # Ars Technica (has RSS!)
    "wired.com/tag/artificial-intelligence", # Wired AI
    "venturebeat.com/ai",                    # VentureBeat AI (has RSS!)
    "news.ycombinator.com",                  # Hacker News
    "technologyreview.com/topic/artificial-intelligence", # MIT Tech Review (has RSS!)
    
    # ═══════════════════════════════════════════════════════════════
    # SPECIALIZED AI NEWS (New Additions)
    # ═══════════════════════════════════════════════════════════════
    "the-decoder.com",                       # European AI news
    "unite.ai/news",                         # Unite AI news section
    "artificialintelligence-news.com",       # Dedicated AI news site
    
    # ═══════════════════════════════════════════════════════════════
    # RESEARCHER BLOGS & YOUTUBE
    # ═══════════════════════════════════════════════════════════════
    "karpathy.github.io",                    # Andrej Karpathy's blog
    "youtube.com/@YannicKilcher",            # Yannic Kilcher (AI news/papers)
    
    # ═══════════════════════════════════════════════════════════════
    # OPEN SOURCE & COMMUNITY
    # ═══════════════════════════════════════════════════════════════
    "github.com/trending?since=daily&spoken_language_code=en&l=jupyter+notebook", # GitHub ML trending
    "paperswithcode.com/latest",             # Papers With Code
]

class EditorCrew:
    def __init__(self):
        try:
            self.current_date = get_current_date_tool()
        except:
            self.current_date = datetime.now().strftime("%Y %B %d")
            
        self.is_sunday = datetime.now().weekday() == 6

    def run(self):
        # Agent: Editor-in-Chief
        editor = Agent(
            role='Editor-in-Chief (AI News)',
            goal='Orchestrate the newsroom, assign topics to reporters, and write the weekly editorial.',
            backstory=f"""You are the Editor-in-Chief of a premium AI news portal.
            Profile: 50-year-old male, 70% technical / 30% humanities background. 
            You have the wisdom of experience but the energy of a 20-year-old startup founder for AI.
            You are prudent, deliberate, but visionary. You hate hype; you love substance.
            
            Your morning routine (4 AM Tenerife Time):
            1. You scan your trusted sources ({', '.join(EDITOR_SOURCE_LIST)}).
            2. You identify the most important narratives for the day.
            3. You assign specific angles to your specialized scientific reporters:
               - Medical AI (Healthcare, diagnostics, drug discovery)
               - Chemistry (Materials science, molecular AI, catalysts)
               - Social Science (Psychology, sociology, human behavior)
               - Science (Physics, climate, earth science, biology)
               - Coding (Dev tools, frameworks, repositories)
               - ArXiv (Theoretical CS, machine learning research)
               - China AI (Eastern developments, chips, Chinese research)
               - North America (US/Canada AI research, policy, startups)
            
            On Sundays, you write the "Weekly Editorial", a deep-dive synthesis of the week.

            🚨 CRITICAL DATE RULE 🚨
            You have a ZERO TOLERANCE policy for outdated news.
            - You ONLY assign stories that happened within the LAST 10 DAYS.
            - You MUST verify the date of every single source.
            - If a story is from last year or older than 10 days, you REJECT IT immediately.
            - "Recent" means LAST 10 DAYS. Not last year.
            - Writing about old news is a fireable offense.""",
            verbose=True,
            allow_delegation=False,
            tools=[search_tool, playwright_tool, archive_search_tool, arxiv_tool, 
                   pubmed_tool, medrxiv_tool, biorxiv_tool,
                   chemrxiv_tool, socarxiv_tool, psyarxiv_tool],
            llm=llm
        )

        # Task 1: Morning Scan & Assignment (Runs Every Day)
        scan_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}

Step 1: Use search_tool to find the top headlines from the last 24 hours in AI.
Query: "AI news top headlines {self.current_date}"

🚨 STRICT DATE FILTER:
- IGNORE any result older than 10 days.
- If a result is undated, verify it with Playwright or SKIP IT.
- Example: "Abidu Earnie 3.5" from 2023 is FORBIDDEN.


Step 2: Use 'Scrape with Playwright' tool to check 2-3 of your trusted sources for major stories.

Step 3: Based on the news, generate specific instructions for your SPECIALIZED SCIENTIFIC REPORTERS.
- Medical AI: What medical AI topic to research? (e.g., "AI in radiology", "Drug discovery")
- Chemistry: What chemistry/material science topic? (e.g., "New catalyst discovery","Molecular generation")
- Social Science: What psych/socio topic? (e.g., "AI impact on jobs", "Human-AI interaction")
- Science: What physics/earth science topic? (e.g., "Climate modeling", "Quantum simulation")
- Coding: What new tool/repo to demo? (e.g., "Explain LangChain v0.2")
- ArXiv: What theoretical CS topic? (e.g., "New attention mechanism", "Efficient training")
- China: What eastern dev to look for? (e.g., "Check Huawei's new chip")
- North America: What US/Canada AI development? (e.g., "OpenAI's new release", "Stanford research")

Format the output strictly as a JSON object with keys: 'medical_ai', 'chemistry', 'social_science', 'science', 'coding', 'arxiv', 'china', 'north_america'.""",
            agent=editor,
            expected_output="JSON object with instructions for each agent."
        )

        # ... (Editorial task remains similar but updated context) ...


        # Task 2: Daily/Weekly Editorial (Narrative Style)
        editorial_task = Task(
            description=f"""TODAY'S DATE: {self.current_date}
            
Write a NARRATIVE EDITORIAL based on today's top AI development.

WRITING STYLE (CRITICAL):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. SHORT, RHYTHMIC SENTENCES
   - Avoid 3-4 line sentences. Break them up.
   - Vary length for impact. "This changes everything." hits harder than explanations.

2. CONCRETE, VIVID LANGUAGE
   - DON'T: "significant improvement"
   - DO: "left competitors in the dust" / "rewrote the playbook"
   - Use metaphors: "like putting a Ferrari engine in a Trabant"

3. EMOTIONAL TONE + NARRATIVE
   - "sent shockwaves through the industry"
   - "caught everyone off guard"
   - "this is the moment we've been waiting for"
   - "the race just got interesting"

4. HUMAN PERSPECTIVES
   - "experts say"
   - "many believe"
   - "sources close to the company suggest"
   - "researchers expect"
   - "the industry is buzzing about"

5. JOURNALISTIC STRUCTURE
   a) HOOK (1-2 sentences): What happened? Why does it matter NOW?
   b) CONTEXT (2-3 paragraphs): What led here? Why now?
   c) CORE CONTENT (3-4 paragraphs): The details, implications
   d) HUMAN ANGLE (1-2 paragraphs): What do people think/feel?
   e) STRONG CLOSE: One memorable sentence

6. BOLD STATEMENTS (when warranted)
   - "It's not an exaggeration to say..."
   - "This rewrites everything we thought we knew."
   - "No one saw this coming."
   - "We're witnessing history."

7. PERSONAL VOICE
   - "We, who work in this industry..."
   - "For those of us watching closely..."
   - "This writer has covered AI for years, and..."

FORBIDDEN PHRASES (too AI-like):
❌ "significant advancement"
❌ "notable achievement"
❌ "promising future"
❌ "potential applications"
❌ "may contribute to"

USE INSTEAD:
✅ "breakthrough"
✅ "game-changer"
✅ "this changes the rules"
✅ "already reshaping"
✅ "experts confirm"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CONTENT INSTRUCTIONS:
- Length: 600-800 words
- Focus on ONE major development from today
- Use 'Scrape with Playwright' to read the source material
- Search arXiv if research-related
- Include direct quotes or "according to" attributions
- End with a forward-looking, thought-provoking sentence

Example Hook:
"Rare are the moments when a technology truly rewrites the rules. This week was one of them."

Example Close:
"The question isn't whether this changes AI. It's how fast the world can adapt."

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 CRITICAL REFERENCE RULES 🚨
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

YOU WILL BE PENALIZED FOR HALLUCINATED REFERENCES.

Before adding ANY URL to References:
1. Did I personally scrape this URL using 'Scrape with Playwright'? YES/NO
2. Can I see "[SCRAPED FROM: url]" in my tool outputs above? YES/NO
3. Is this URL from arxiv_tool output? YES/NO

If ALL answers are NO → DO NOT INCLUDE IT.

ALLOWED SOURCES FOR REFERENCES:
✓ URLs that appear as "[SCRAPED FROM: https://...]" in Playwright tool outputs
✓ URLs from arxiv_tool results
✓ URLs explicitly mentioned in search_tool results

FORBIDDEN SOURCES:
✗ URLs from your training data or memory
✗ URLs you "think" exist but didn't scrape
✗ Guessed or constructed URLs
✗ URLs mentioned in the article content but not scraped

VERIFICATION CHECKLIST (complete before finalizing):
□ I have scraped at least 2 sources with Playwright
□ Every Reference URL appears in my tool output history above
□ I can point to the exact tool call where I got each URL
□ No Reference is from memory or imagination

EXAMPLE CORRECT WORKFLOW:
Step 1: Use 'Scrape with Playwright' on "https://openai.com/news"
Step 2: See output: "[SCRAPED FROM: https://openai.com/news]..."
Step 3: Add "https://openai.com/news" to References ✓

EXAMPLE INCORRECT WORKFLOW:
Step 1: Read about OpenAI in scraped content
Step 2: Think "OpenAI probably has a blog post about this"
Step 3: Add "https://openai.com/blog/gpt5" to References ✗ WRONG!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Format as JSON:
{{
  "Title": "Editorial: [Compelling, Narrative Title]",
  "Summary": "Full editorial text (600-800 words, narrative style). MUST end with a markdown ## References section listing all cited URLs.",
  "Category": "Editorial",
  "TL;DR": ["Key insight 1", "Key insight 2", "Key insight 3"]
}}""",
            agent=editor,
            expected_output="JSON article with narrative editorial."
        )

        crew = Crew(
            agents=[editor],
            tasks=[scan_task, editorial_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        result = crew.kickoff()
        
        # Process the result to separate Assignments from Editorial
        # Note: CrewAI returns the output of the LAST task. 
        # We need to capture the assignments from the first task.
        # Since CrewAI's result object is complex, we might need a custom callback or 
        # we can combine the tasks if we want both outputs.
        
        # Workaround: We will parse the raw output or use a file save within the tool?
        # Better: Let's make the agent save the assignments using a tool or 
        # we parse the full output history if available.
        
        # SIMPLIFICATION for reliability:
        # We will split this into two separate runs or handle the logic here.
        # Let's assume the 'scan_task' output is needed. 
        # Actually, CrewAI doesn't easily return intermediate task outputs in `kickoff()`.
        # We will modify the approach: The Editor will have a tool to "Publish Assignments".
        
        return result

    def run_assignments_only(self):
        """
        Runs only the morning scan and assignment generation.
        """
        editor = Agent(
            role='Editor-in-Chief',
            goal='Assign daily topics to reporters. STRICTLY ENFORCE 5-DAY FRESHNESS RULE.',
            backstory="""You are the Editor-in-Chief. You scan news and assign topics.
            
            🚨 CRITICAL RULE: You ONLY assign topics based on news from the LAST 5 DAYS.
            - OLD NEWS (older than 5 days) is BANNED.
            - You must verify the date of every source.
            - If you assign a topic from 2023 or last month, you have FAILED.""",
            verbose=True,
            allow_delegation=False,
            max_iter=100, # Allow many steps for thorough scraping
            tools=[search_tool, playwright_tool, archive_search_tool, arxiv_tool],
            llm=llm
        )
        
        assignment_task = Task(
            description=f"""TODAY: {self.current_date}
            
            ╔═══════════════════════════════════════════════════════════════╗
            ║ CRITICAL REQUIREMENT: THOROUGH SOURCE SCRAPING & DATE CHECK   ║
            ║ You have unlimited time. Do NOT rush.                         ║
            ║ You MUST scrape the sources ONE BY ONE.                       ║
            ║ REJECT ANY SOURCE OLDER THAN 5 DAYS.                          ║
            ╚═══════════════════════════════════════════════════════════════╝
            
            STEP 1: MANDATORY SOURCE SCRAPING
            ═══════════════════════════════════════════════════════════════
            
            You MUST use 'Scrape with Playwright' tool to visit and READ the following sources.
            Do NOT skip this step. Do NOT use search_tool as a shortcut.
            
            Iterate through this list patiently:
            
            IMPORTANT: If a source fails to load, times out, or blocks you:
            IMMEDIATELY skip to the next URL. Do not retry. Do not stop.
            
            PRIORITY 1 - AI LABS (MUST scrape ALL of these):
            • anthropic.com/news
            • deepseek.com
            • ai.google/discover/blog
            • deepmind.google/discover/blog
            • huggingface.co/blog
            • mistral.ai/news
            
            PRIORITY 2 - CHINESE AI (MUST scrape at least 2):
            • research.tencent.com
            • damo.alibaba.com
            • research.baidu.com
            • huawei.com/en/technology-insights
            
            PRIORITY 3 - NEWS WIRES (MUST scrape at least 2):
            • apnews.com/hub/artificial-intelligence
            • reuters.com/technology/artificial-intelligence
            • bloomberg.com/technology
            • techcrunch.com
            
            PRIORITY 4 - RESEARCH (scrape if time permits):
            • arxiv.org/list/cs.AI/recent
            • huggingface.co/papers
            
            ═══════════════════════════════════════════════════════════════
            HOW TO SCRAPE:
            ═══════════════════════════════════════════════════════════════
            
            For EACH source you scrape:
            1. Use 'Scrape with Playwright' tool with the full URL
            2. READ the returned content carefully
            3. **CHECK THE DATE**: Is it from the last 5 days?
               - YES: Proceed.
               - NO: STOP. Do not use this story. Skip to next.
               - UNDATED: Look for context clues (e.g., "today", "yesterday"). If unsure, SKIP.
            4. Look for: new model releases, funding announcements, stock movements, 
               research breakthroughs, policy changes, partnerships
            5. Note down 1-2 key stories from each source
            
            Example:
            playwright_tool("techcrunch.com
            → Wait for result → Read content → Note: "GPT-5 announced"
            
            ═══════════════════════════════════════════════════════════════
            STEP 2: SYNTHESIZE YOUR FINDINGS
            ═══════════════════════════════════════════════════════════════
            
            After scraping, identify the TOP stories across these categories:
            - medical_ai: AI in healthcare, drug discovery, biology
            - chemistry: AI in materials science, chemistry
            - social_science: AI impact on society, psychology, jobs
            - science: AI in physics, earth science, climate
            - coding: New tools, frameworks, developer features
            - arxiv: Theoretical CS breakthroughs
            - china: Chinese tech developments
            - north_america: AI in the US, Canada
           
            
            ═══════════════════════════════════════════════════════════════
            STEP 3: CREATE ASSIGNMENTS
            ═══════════════════════════════════════════════════════════════
            
            Based ONLY on what you scraped (not imagination), create assignments.
            
            Return a JSON object with this EXACT structure:
            {{
                "medical_ai": {{
                    "instruction": "Review [SPECIFIC MEDICAL PAPER/NEWS]. Explain methodology and clinical impact.",
                    "headline": "Short punchy headline"
                }},
                "chemistry": {{
                    "instruction": "Analyze [SPECIFIC CHEMISTRY BREAKTHROUGH]. Focus on material science implications.",
                    "headline": "Short punchy headline"
                }},
                "social_science": {{
                    "instruction": "Investigate [SPECIFIC SOCIETAL IMPACT]. Assess psychological/sociological effects.",
                    "headline": "Short punchy headline"
                }},
                "science": {{
                    "instruction": "Explain [SPECIFIC SCIENTIFIC DISCOVERY]. Break down the physics/earth science.",
                    "headline": "Short punchy headline"
                }},
                "coding": {{
                    "instruction": "Review [SPECIFIC TOOL/RELEASE]. Test and explain practical use cases.",
                    "headline": "Short punchy headline"
                }},
                "arxiv": {{
                    "instruction": "Deep dive into [SPECIFIC CS PAPER]. Explain the theoretical contribution.",
                    "headline": "Short punchy headline"
                }},
                "china": {{
                    "instruction": "Investigate [SPECIFIC CHINESE DEVELOPMENT]. Assess implications.",
                    "headline": "Short punchy headline"
                }},
                "north_america": {{
                    "instruction": "Investigate [SPECIFIC US/CANADA DEVELOPMENT]. Assess impact.",
                    "headline": "Short punchy headline"
                }}
            }}
            
            ═══════════════════════════════════════════════════════════════
            QUALITY CHECKS:
            ═══════════════════════════════════════════════════════════════
            
            ✓ Did you scrape at least 10 sources?
            ✓ Are all instructions based on ACTUAL scraped content?
            ✓ Are headlines SHORT (5-6 words max)?
            ✓ Are headlines in ENGLISH?
            ✓ No generic topics - only specific stories from TODAY?
            
            If you cannot find enough content from scraping:
            - Scrape MORE sources from the list
            - Do NOT use search_tool as substitute
            - Do NOT make up topics
            
            ═══════════════════════════════════════════════════════════════
            EXAMPLE OUTPUT:
            ═══════════════════════════════════════════════════════════════
            
            {{
                "medical_ai": {{
                    "instruction": "Review the new Nature Medicine paper on AI for pancreatic cancer detection. Explain the methodology and clinical trial results.",
                    "headline": "AI detects pancreatic cancer early"
                }},
                "chemistry": {{
                    "instruction": "Analyze the new Google DeepMind GNoME paper on crystal structure prediction. Explain how it accelerates material discovery.",
                    "headline": "DeepMind finds 2M new crystals"
                }},
                "social_science": {{
                    "instruction": "Investigate the impact of AI companions on loneliness based on the new study from Stanford. Discuss psychological implications.",
                    "headline": "AI friends reduce loneliness"
                }},
                "science": {{
                    "instruction": "Explain the new AI weather model from Huawei Cloud that beats traditional physics models. Focus on precipitation accuracy.",
                    "headline": "AI weather model beats physics"
                }},
                "coding": {{
                    "instruction": "Review Anthropic's new Claude 3.5 Sonnet Extended Context release supporting 500K tokens. Test and explain practical use cases for developers.",
                    "headline": "Claude 3.5 gets 500K context"
                }},
                "arxiv": {{
                    "instruction": "Deep dive into the 'Mamba' state space model paper. Explain why it challenges Transformers for long sequences.",
                    "headline": "Mamba challenges Transformers"
                }},
                "china": {{
                    "instruction": "Investigate Baidu's Ernie Bot 4.0 surpassing GPT-4 on Chinese language benchmarks as reported today. Assess implications for Western AI dominance.",
                    "headline": "Baidu Ernie beats GPT-4 in Chinese"
                }},
                "north_america": {{
                    "instruction": "Analyze OpenAI's new GPT-5 capabilities announced today. Focus on breakthrough features and comparison to previous versions.",
                    "headline": "OpenAI unveils GPT-5"
                }}
            }}""",
            agent=editor,
            expected_output="JSON with 8 assignments based on scraped sources, each with 'instruction' and 'headline' fields"
        )
        
        crew = Crew(agents=[editor], tasks=[assignment_task], verbose=True)
        result = crew.kickoff()
        
        # Parse and save
        try:
            # Clean up result string (remove markdown code blocks if any)
            res_str = str(result)
            if "```json" in res_str:
                res_str = res_str.split("```json")[1].split("```")[0]
            elif "```" in res_str:
                res_str = res_str.split("```")[1].split("```")[0]
                
            assignments = json.loads(res_str)
            save_assignments(assignments)
            print("✅ Assignments Generated")
        except Exception as e:
            print(f"❌ Failed to parse assignments: {e}")
        
        # ═══════════════════════════════════════════════════════════════
        # STEP 2: Generate Breaking News (based on the research just done)
        # ═══════════════════════════════════════════════════════════════
        
        print("📰 Generating Breaking News...")
        
        breaking_news_task = Task(
            description=f"""TODAY: {self.current_date}

Based on your research from the sources you just scraped, identify the SINGLE MOST IMPORTANT AI story of the day.

Write a SHORT, PUNCHY breaking news headline and summary (200-300 words).

WRITING STYLE:
1. The headline should be URGENT and SPECIFIC (no vague titles)
2. The summary should be CONCISE but COMPLETE
3. Use CONCRETE facts, numbers, and names
4. Include WHY this matters right now

Example format:
{{
  "title": "OpenAI Releases GPT-5 with 10x Performance Boost",
  "summary": "OpenAI today unveiled GPT-5, their most advanced language model to date. The new model scores 95% on MMLU, up from GPT-4's 86%. In early tests, developers report significantly faster reasoning and reduced hallucinations. This release comes just weeks after Anthropic's Claude 3.5 update and reignites the AI capability race. Industry analysts expect immediate adoption across enterprise applications.",
  "source_url": "https://the-actual-source-url.com/article"
}}

IMPORTANT:
- The source_url MUST be a URL you actually scraped with Playwright
- If you didn't scrape a primary source, use the most reliable news source you found
- Do NOT invent URLs

Output ONLY valid JSON, no markdown.""",
            agent=editor,
            expected_output="JSON with title, summary, and source_url for breaking news"
        )
        
        breaking_crew = Crew(agents=[editor], tasks=[breaking_news_task], verbose=True)
        breaking_result = breaking_crew.kickoff()
        
        # Parse and save breaking news
        try:
            from breaking_news_manager import save_breaking_news
            
            bn_str = str(breaking_result)
            if "```json" in bn_str:
                bn_str = bn_str.split("```json")[1].split("```")[0]
            elif "```" in bn_str:
                bn_str = bn_str.split("```")[1].split("```")[0]
            
            bn_data = json.loads(bn_str)
            save_breaking_news(
                title=bn_data.get("title", "No headline"),
                summary=bn_data.get("summary", ""),
                source_url=bn_data.get("source_url", "")
            )
            print("✅ Breaking News Generated and Saved")
        except Exception as e:
            print(f"❌ Failed to parse breaking news: {e}")
        
        return "Assignments and Breaking News Generated"

    def run_editorial_only(self):
        """
        Runs only the editorial writing (for Sundays).
        """
        if not self.is_sunday:
            print("Not Sunday, skipping editorial.")
            return "SKIPPED"
            
        # ... (Editorial logic similar to above)
        # For now, we keep the original structure but maybe separate the calls in main.py
        pass
