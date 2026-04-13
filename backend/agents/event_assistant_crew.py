import os
from crewai import Agent, Task, Crew, Process
from tools.search_tools import search_tool
from tools.date_tools import get_current_date_tool
from rate_limiter import gemini_rate_limiter
from model_config import get_model_config

llm = get_model_config("event_assistant")

# Comprehensive Tech Event & Conference Sources
TECH_EVENT_SOURCES = [
    # ═══════════════════════════════════════════════════════════════
    # MAJOR GLOBAL TECH CONFERENCES
    # ═══════════════════════════════════════════════════════════════
    "nvidia.com/gtc",                       # NVIDIA GTC (GPU Technology Conference)
    "google.io",                            # Google I/O
    "microsoft.com/en-us/ignite",          # Microsoft Ignite
    "openai.com/devday",                   # OpenAI DevDay
    "developer.apple.com/wwdc",            # Apple WWDC
    "aws.amazon.com/events/reinvent",      # AWS re:Invent
    "meta.com/connect",                    # Meta Connect
    "developer.nvidia.com/events",         # NVIDIA Developer Events
    
    # ═══════════════════════════════════════════════════════════════
    # AI/ML ACADEMIC CONFERENCES
    # ═══════════════════════════════════════════════════════════════
    "neurips.cc",                          # NeurIPS
    "icml.cc",                             # ICML (International Conference on Machine Learning)
    "iclr.cc",                             # ICLR (International Conference on Learning Representations)
    "cvpr.thecvf.com",                     # CVPR (Computer Vision and Pattern Recognition)
    "aaai.org/conference",                 # AAAI Conference
    "aclweb.org",                          # ACL (Association for Computational Linguistics)
    "siggraph.org",                        # SIGGRAPH
    
    # ═══════════════════════════════════════════════════════════════
    # CHINESE AI EVENTS & CONFERENCES (PRIORITY)
    # ═══════════════════════════════════════════════════════════════
    "waic.ai",                             # World AI Conference (Shanghai)
    "baidu.com/create",                    # Baidu Create AI Developer Conference
    "cloud.tencent.com/developer/events",  # Tencent Cloud Developer Events
    "alibaba-cloud.medium.com",            # Alibaba Cloud Events
    "huawei.com/en/events",                # Huawei Connect
    "zhihu.com/topic/ai",                  # Zhihu AI discussions (event announcements)
    
    # Chinese Cities - Tech Event Aggregators
    "technode.com/events",                 # TechNode China Events
    "kr-asia.com/events",                  # KrASIA Tech Events (covers China)
    "meetup.com/cities/cn",                # Meetup China
    
    # ═══════════════════════════════════════════════════════════════
    # RESEARCH INSTITUTIONS - EVENTS
    # ═══════════════════════════════════════════════════════════════
    # Canada
    "mila.quebec/en/events",               # Mila Quebec AI Institute (Yoshua Bengio)
    "vectorinstitute.ai/events",           # Vector Institute Toronto
    "amii.ca/events",                      # Alberta Machine Intelligence Institute
    
    # China
    "air.tsinghua.edu.cn",                 # Tsinghua University AI Research Institute
    "iiis.tsinghua.edu.cn",                # Tsinghua IIIS (Institute for Interdisciplinary Information Sciences)
    "sist.shanghaitech.edu.cn",            # ShanghaiTech SIST
    "ai.pku.edu.cn",                       # Peking University AI
    "lamda.nju.edu.cn",                    # Nanjing University LAMDA
    
    # US & Europe
    "hai.stanford.edu/events",             # Stanford HAI
    "mit.edu/events",                      # MIT Events
    "csail.mit.edu/news",                  # MIT CSAIL
    "bair.berkeley.edu/blog",              # Berkeley AI Research
    "deepmind.google/discover/blog",       # DeepMind Events
    
    # ═══════════════════════════════════════════════════════════════
    # TECH EVENT PLATFORMS & AGGREGATORS
    # ═══════════════════════════════════════════════════════════════
    "eventbrite.com/d/online/ai",          # Eventbrite AI Events
    "lu.ma/discover/artificial-intelligence", # Luma AI Events
    "10times.com/artificial-intelligence", # 10times Conference Directory
    "conferencealerts.com/artificial-intelligence", # Conference Alerts
    "techinasia.com/events",               # Tech in Asia Events
    "techcrunch.com/events",               # TechCrunch Events
    
    # ═══════════════════════════════════════════════════════════════
    # DEVELOPER & STARTUP EVENTS
    # ═══════════════════════════════════════════════════════════════
    "slush.org",                           # Slush (Startup & Tech)
    "websummit.com",                       # Web Summit
    "collisionconf.com",                   # Collision Conference
    "techcrunch.com/disrupt",              # TechCrunch Disrupt
    "ycombinator.com/events",              # Y Combinator Events
]

class EventAssistantCrew:
    def __init__(self):
        try:
            self.current_date = get_current_date_tool()
        except:
            from datetime import datetime
            self.current_date = datetime.now().strftime("%Y-%m-%d")

    def run(self):
        # Using Researcher role for deep investigation
        event_researcher = Agent(
            role='Senior Tech Event Intelligence Analyst',
            goal='Discover and catalog all upcoming AI/tech conferences, workshops, and major events with precise dates and details.',
            backstory=f"""You are the world's most thorough tech event researcher.
            
            Your specialty: Finding FUTURE AI/ML/tech events that others miss.
            
            Geographic priority:
            - Chinese tech hubs: Shenzhen, Chengdu, Hong Kong, Shanghai, Beijing
            - Global AI research centers: Mila (Montreal), Tsinghua (Beijing), Stanford, MIT
            
            You are meticulous. You scrape actual event pages, verify dates, and never guess.
            You have unlimited time and computational resources for this task.
            
            TODAY IS {self.current_date}.
            
            CRITICAL: You ONLY return events AFTER today's date. Past events are irrelevant.""",
            verbose=True,
            allow_delegation=False,
            max_iter=150,  # Allow many iterations for thorough research
            tools=[search_tool],
            llm=llm
        )

        research_task = Task(
            description=f"""TODAY'S EXACT DATE: {self.current_date}

═══════════════════════════════════════════════════════════════
🎯 MISSION: FIND ALL UPCOMING TECH EVENTS (10+ EVENTS MINIMUM)
═══════════════════════════════════════════════════════════════

PHASE 1: SYSTEMATIC SCRAPING (MANDATORY)
────────────────────────────────────────

You MUST use 'Scrape with Playwright' to check these priority sources:

1. CHINESE TECH EVENTS (HIGH PRIORITY):
   - https://waic.ai (World AI Conference Shanghai)
   - https://baidu.com/create (Baidu Create)
   - https://technode.com/events
   - https://kr-asia.com/events
   - Search for: "AI conference Shenzhen 2025"
   - Search for: "tech event Beijing 2025"
   - Search for: "machine learning Hong Kong 2025"

2. CANADIAN RESEARCH INSTITUTIONS:
   - https://mila.quebec/en/events (Mila - Yoshua Bengio's institute)
   - https://vectorinstitute.ai/events (Vector Institute Toronto)
   - https://amii.ca/events (Alberta Machine Intelligence)

3. CHINESE UNIVERSITIES:
   - https://air.tsinghua.edu.cn (Tsinghua AI Research)
   - https://ai.pku.edu.cn (Peking University)
   - Search for: "Tsinghua AI workshop 2025"

4. MAJOR GLOBAL CONFERENCES:
   - https://nvidia.com/gtc
   - https://neurips.cc
   - https://icml.cc
   - https://iclr.cc
   - https://google.io
   - https://microsoft.com/en-us/ignite

5. EVENT AGGREGATORS:
   - https://eventbrite.com/d/online/ai
   - https://lu.ma/discover/artificial-intelligence
   - https://10times.com/artificial-intelligence

PHASE 2: DEEP SEARCH (USE SEARCH TOOL)
───────────────────────────────────────

Search for recent announcements about:
- "AI conference 2025 dates"
- "machine learning summit 2025"
- "NeurIPS 2025 dates"
- "CVPR 2025 location"
- "developer conference China 2025"
- "Shenzhen tech event December 2025"
- "Beijing AI summit 2026"

PHASE 3: VALIDATION & FILTERING
────────────────────────────────

For EACH event found:
✓ Verify the date is AFTER {self.current_date}
✓ Extract exact dates (e.g., "March 17-20, 2025")
✓ Get the official URL
✓ Confirm it's a real event (not speculation)

CRITICAL RULES:
═══════════════

❌ FORBIDDEN:
- Past events (before {self.current_date})
- Events without confirmed dates
- Guessed or approximated dates
- Made-up events (like "NVIDIA GTC 2025" if you didn't actually scrape it)

✅ REQUIRED:
- MINIMUM 10 events
- All events MUST be future (after {self.current_date})
- Mix of: academic conferences, industry events, workshops
- Geographic diversity (include Chinese cities if events found)
- Exact dates and official URLs

RESEARCH DEPTH:
───────────────

You are NOT time-constrained. Scrape thoroughly:
- Spend 5-10 tool calls on Chinese sources alone
- Check university calendars carefully
- Verify dates on official sites
- Look for smaller workshops too (not just mega-conferences)

OUTPUT GOAL: 15-30 events (not just 4-5)
""",
            agent=event_researcher,
            expected_output="Comprehensive research notes with verified event details, dates, and sources."
        )

        compilation_task = Task(
            description=f"""Based on the research, compile a JSON calendar.

FORMATTING INSTRUCTIONS:
────────────────────────

{{
  "events": [
    {{
      "name": "Event Exact Name",
      "date": "Month DD-DD, YYYY" or "Month DD, YYYY",
      "location": "City, Country" or "Online",
      "description": "Brief but specific description (50-100 words). Include key speakers if known.",
      "url": "https://official-event-url.com"
    }},
    ...
  ]
}}

QUALITY CHECKS BEFORE SUBMITTING:
──────────────────────────────────

1. Are ALL events AFTER {self.current_date}? (YES/NO)
2. Do I have at least 10 events? (YES/NO)
3. Are all URLs real (from scraping)? (YES/NO)
4. Did I include Chinese city events if found? (YES/NO)
5. Did I include research institution events? (YES/NO)

If any answer is NO, GO BACK AND RESEARCH MORE.

FINAL OUTPUT: Return ONLY the JSON object. No extra text.""",
            agent=event_researcher,
            expected_output="JSON object with 'events' array containing 10+ future tech/AI events."
        )

        crew = Crew(
            agents=[event_researcher],
            tasks=[research_task, compilation_task],
            verbose=True,
            process=Process.sequential
        )

        gemini_rate_limiter.wait_if_needed()
        return crew.kickoff()
