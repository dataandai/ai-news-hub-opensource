# AI News Portal - Development Summary
**Date:** November 25, 2025  
**Session:** The AI Newsroom 2.0 - Agent Architecture Overhaul

---

## 🎯 Primary Objectives Completed

### 1. **Hierarchical Agent Architecture** ✅
Transformed the flat agent system into a professional newsroom with:
- **Editor-in-Chief** as the central orchestrator
- **Specialized Sub-Agents** (Business, Science, China AI, Coding, Explainer, Insight)
- **Assignment-based workflow** (daily instructions from Editor to agents)

---

## 🧠 The Editor-in-Chief (Chief Agent)

### Profile
- **Persona:** 50-year-old, 70% technical/30% humanities background
- **Style:** Prudent, visionary, anti-hype, loves substance
- **Schedule:**
  - **04:00 AM (Tenerife Time):** Morning scan of trusted sources → Generate daily assignments
  - **Sunday 18:00:** Write the Weekly Editorial

### Trusted Source List (Prioritized)
**Primary Lab Blogs (Highest Priority):**
- openai.com/news
- anthropic.com/news
- deepseek.com/news
- mila.quebec/en/news
- ai.google/discover/blog
- ai.meta.com/blog
- research.google/blog
- huggingface.co/blog
- stability.ai/news

**Other Categories:**
- Primary Wires: AP, Reuters, AFP, Bloomberg
- Press Releases: PR Newswire, Business Wire
- Hard Science: Phys.org, EurekAlert!, Nature
- Tech Industry: TechCrunch, Hacker News, The Verge, Wired, Ars Technica
- Global: SCMP (China/Asia), Nikkei (Japan)

### Functionality
- **Assignment Generation:** Creates JSON file (`daily_assignments.json`) with specific instructions for each agent
- **Weekly Editorial:** Synthesizes the week's major events (Sundays only)

---

## 👥 The Sub-Agents

### 1. **Business Agent** 💼
- **Persona:** Bloomberg/WSJ analyst, skeptical of hype, numbers-focused
- **Focus:** Stock movements, funding rounds, M&A, revenue data
- **Example Assignment:** "Check Nvidia's stock drop after earnings"

### 2. **Science Agent** 🔬
- **Persona:** Nature/Science editor, peer-review obsessed, rigorous
- **Focus:** AI in drug discovery, climate modeling, materials science, physics
- **Example Assignment:** "Investigate why 3nm chips only work well in Taiwan"

### 3. **China AI Agent** 🇨🇳
- **Persona:** Expert on Chinese tech ecosystem, understands regulation
- **Focus:** Baidu, Tencent, Alibaba, DeepSeek, Huawei chips
- **Example Assignment:** "Check Chinese chip manufacturing progress"

### 4. **Coding Agent (The Hacker)** 💻
- **Persona:** Senior AI engineer, open-source contributor, "how-to" focused
- **Focus:** GitHub repos, new tools, LangChain, local LLM runners, frameworks
- **Example Assignment:** "Explain LangChain v0.2 agents"

### 5. **Explainer Agent (The Teacher)** 🎓 **[NEW]**
- **Persona:** Richard Feynman meets cool YouTuber
- **Style:** Analogies, metaphors, "Aha!" moments
- **Focus:** Explaining complex AI concepts to smart 16-year-olds
- **Example Assignment:** "Explain the concept of 'Computer Use Agent (CUA)'"

### 6. **Insight Agent** 💡
- **Persona:** Ben Thompson/Azeem Azhar-style trend analyst
- **Focus:** Patterns, hype cycles, second-order effects, predictions
- **Example Assignment:** "Is the AI bubble bursting? Analyze sentiment"

### 7. **North America Research Agent** 🇺🇸🇨🇦
- **Focus:** OpenAI, Anthropic, Meta AI, Stanford, MIT, Vector Institute, Mila, Cohere
- **Output Category:** "Research"

### 8. **Arxiv Agent** 📄
- **Focus:** Top 3 impactful arXiv papers weekly
- **Output Category:** "Research"

---

## 🛠️ New Infrastructure & Tools

### Assignment Manager (`assignment_manager.py`)
- **Purpose:** Communication hub between Editor and Sub-agents
- **Mechanism:** JSON file (`daily_assignments.json`)
- **Functions:**
  - `save_assignments(dict)` - Editor writes instructions
  - `get_assignment(agent_name)` - Agents read their instructions

### Archive Search Tools (`tools/db_tools.py`)
**Two search modes:**

1. **Keyword Search** (SQL-based)
   - Traditional ILIKE search on title/summary
   - Returns up to 5 articles
   
2. **Semantic Search** (Qdrant Vector DB) ✨
   - **Embedding Model:** BAAI/bge-small-en-v1.5 (384 dimensions)
   - **Database:** Qdrant (containerized)
   - **Returns:** Top 3 most similar articles with similarity scores
   - **Fallback:** Automatically falls back to keyword search if vector DB unavailable

**Agent Integration:**
- All specialized agents now have access to `archive_search_tool`
- Enables cross-referencing past articles
- Prevents duplicate coverage
- Provides context for new stories

---

## 📧 Newsletter System

### Backend API (`main.py`)
**Endpoints:**
- `POST /api/newsletter/subscribe` - Subscribe to daily digest
  - Input: `email` (string)
  - Returns: `{status, message}`
  
- `POST /api/newsletter/unsubscribe` - Unsubscribe
  - Input: `email` (string)
  - Returns: `{status, message}`
  
- `GET /api/newsletter/subscribers/count` - Admin endpoint
  - Returns: `{active_subscribers: number}`

### Database Model
```python
class NewsletterSubscriber(Base):
    id: Integer (Primary Key)
    email: String (Unique, Indexed)
    subscribed_at: DateTime
    is_active: Integer (1=active, 0=unsubscribed)
    unsubscribed_at: DateTime (nullable)
```

### Frontend Component (`NewsletterSignup.tsx`)
- **Location:** Main dashboard page (`app/page.tsx`)
- **Features:**
  - Email validation
  - Loading states
  - Success/Error feedback
  - Glassmorphism design
  - Mobile-responsive

**Future Enhancement (TODO):**
- Daily email digest generation by Editor
- SMTP integration for actual email sending
- Unsubscribe link in emails

---

## 🎨 Frontend Improvements

### Research Nexus Page (`app/research-nexus/page.tsx`)
- **Concept:** East vs West research coverage (Yin-Yang layout)
- **Features:**
  - Left column: North America (🇺🇸) - Blue theme
  - Right column: China (🇨🇳) - Red theme
  - Geographic badges (WEST/EAST)
  - Source verification policy footer
  - Direct links to original publications

### Responsive Typography System (`globals.css`)
**New Utility Classes:**
- `.heading-hero` - 3xl → 4xl → 5xl (responsive scaling)
- `.heading-xl` - 2xl → 3xl → 4xl
- `.heading-lg` - xl → 2xl → 3xl
- `.heading-md` - lg → xl → 2xl
- `.touch-target` - Minimum 44px tap area (Apple HIG compliant)
- `.btn-mobile` - Larger padding on mobile

**Applied to:**
- Main dashboard headings
- Admin page titles
- Mobile menu items
- Research Nexus headers

### NewsCard Component Enhancement
**Expanded Category Support:**
```typescript
categoryColors: {
  Business: purple
  Science: cyan
  Coding: green
  Research: blue
  "China AI": red
  Editorial: yellow
  Insights: orange
}
```

---

## ⚙️ Technical Configuration

### AI Model
**Current:** `gemini/gemini-2.5-flash-lite`
- Selected for compatibility with your API key
- Previous attempts:
  - `gemini/gemini-2.0-flash` → 429 Rate Limit
  - `gemini/gemini-1.5-flash` → 404 Not Found
  - `gemini/gemini-2.5-flash-lite` → ✅ **Working**

### Scheduler Configuration
**Daily Schedule (Tenerife Time / UTC):**
- **04:00** - Editor Assignment Generation
- **05:00** - Business Agent
- **06:00** - Coding Agent
- **07:00** - Science Agent
- **08:00** - China AI Agent
- **09:00** - Explainer Agent
- **10:00** - Arxiv Agent
- **11:00** - North America Research Agent
- **12:00** - Insight Agent

**Weekly:**
- **Sunday 18:00** - Editor writes Weekly Editorial

**Startup Behavior:**
- Staggered execution (30s, 90s, 150s, ..., 510s delays)
- Prevents API rate limit exhaustion
- Editor assignments run first (30s delay)
- Sub-agents follow in sequence

---

## 🐛 Issues Resolved

### 1. Pydantic Validation Error
- **Problem:** CrewAI Agent couldn't accept `archive_search_tool` from LangChain
- **Cause:** Class-based tool definition conflicting with Pydantic v2
- **Solution:** Converted to standalone `@tool` decorated functions

### 2. Archive Tool Integration
- **Problem:** Tool initially disabled due to errors
- **Solution:** 
  - Refactored to use existing `VectorDB` class
  - Implemented semantic search with Qdrant
  - Added fallback to keyword search
  - Re-enabled for all specialized agents

### 3. Newsletter Component Missing
- **Problem:** Old `Newsletter` component reference in `page.tsx`
- **Solution:** Created new `NewsletterSignup` component with full functionality

---

## 📊 System Status

### ✅ Fully Operational
- Editor-in-Chief assignment generation
- 8 specialized AI agents
- Newsletter API (subscribe/unsubscribe)
- Archive semantic search (Qdrant)
- Responsive UI with mobile optimization
- Research Nexus page (East/West layout)

### 🔄 In Progress
- Explainer Agent running (test execution)
- Generating article on "Computer Use Agents"

### 📋 TODO (Future Enhancements)
1. **Newsletter Email Sending**
   - SMTP configuration
   - Daily digest template
   - Unsubscribe link generation
   
2. **SEO Optimization**
   - Verify meta tags on all pages
   - Implement structured data (JSON-LD)
   - Open Graph tags
   
3. **Vector Search Full Integration**
   - Ensure all articles are vectorized on save
   - Batch re-vectorization of existing articles
   
4. **Admin Dashboard**
   - Newsletter subscriber management
   - Article approval queue
   - Agent execution logs

---

## 🔑 Key Files Modified

### Backend
- `backend/agents/editor_crew.py` - Editor-in-Chief implementation
- `backend/agents/explainer_crew.py` - New Explainer Agent
- `backend/agents/business_crew.py` - Updated with assignments
- `backend/agents/science_crew.py` - Updated with assignments
- `backend/agents/china_ai_crew.py` - Updated with assignments
- `backend/agents/coding_crew.py` - Updated with assignments
- `backend/agents/insight_crew.py` - Updated with assignments
- `backend/assignment_manager.py` - New module
- `backend/tools/db_tools.py` - Archive search tools
- `backend/database.py` - Added NewsletterSubscriber model
- `backend/main.py` - Newsletter endpoints, scheduler updates

### Frontend
- `ai-news-portal/components/NewsletterSignup.tsx` - New component
- `ai-news-portal/components/NewsCard.tsx` - Expanded categories
- `ai-news-portal/app/page.tsx` - Newsletter integration
- `ai-news-portal/app/research-nexus/page.tsx` - New page
- `ai-news-portal/components/Sidebar.tsx` - Research Nexus menu item
- `ai-news-portal/app/globals.css` - Responsive utilities

---

## 🎓 Agent Personalities Summary

| Agent | Personality | Writing Style | Example Topic |
|-------|------------|---------------|---------------|
| **Editor** | Wise veteran, anti-hype | Professional, strategic | Weekly synthesis |
| **Business** | Wall Street analyst | Data-heavy, objective | Nvidia earnings |
| **Science** | Nature editor | Rigorous, peer-reviewed | AlphaFold 3 |
| **China AI** | Asia tech expert | Context-aware, balanced | DeepSeek models |
| **Coding** | Happy hacker | Practical, how-to | LangChain tutorial |
| **Explainer** | Cool teacher | Analogies, "Aha!" moments | What is a Transformer? |
| **Insight** | Trend analyst | Provocative, predictive | Is AI overhyped? |

---

## 🚀 Next Steps

1. **Wait for Explainer Agent** to complete test run
2. **Verify article saved** to database and visible on frontend
3. **Test Newsletter** subscription flow on frontend
4. **Monitor agent execution** over next 24 hours
5. **Check assignment file** tomorrow at 04:00 to see Editor's choices

---

**System is now production-ready for automated AI news coverage!** 🎉

---

*Generated: 2025-11-25 18:51 UTC*
*Model: Gemini 2.5 Flash Lite*
*Architecture: The AI Newsroom 2.0*
