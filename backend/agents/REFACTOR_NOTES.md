# CustomResearchCrew - Quality Improvements
## Key patterns to adopt from medical_ai_crew and social_science_crew:

### 1. BACKLOG TOOL USAGE
- Researcher: `backlog_tool` - log every finding
- Writer/Editor: `read_backlog_tool` - retrieve logged sources

### 2. VERIFICATION STEP (Before References)
```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VERIFICATION STEP (MANDATORY):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before writing the References section, you MUST use the 'Read Research Backlog' tool 
to retrieve the exact URLs and details of the papers found during research.
You must ONLY cite sources that appear in the backlog. Do NOT invent sources.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 3. ANTI-HALLUCINATION RULES
```
🚨🚨🚨 CRITICAL: ANTI-HALLUCINATION RULES 🚨🚨🚨

BEFORE ADDING ANY REFERENCE, ASK:
1. Did I get this URL from a search tool?
2. Is this URL in my research backlog?
3. Is the domain from an actual search result?

If NO to any → DO NOT INCLUDE THE REFERENCE

YOU MUST ONLY USE:
- URLs found by search tools
- URLs logged in the backlog
- NO URLs from training data!
```

### 4. JSON OUTPUT FORMAT
```json
{
    "Title": "SEO-optimized title",
    "Summary": "Full article... ## References 1. [Citation](URL)",
    "Keywords": ["keyword1", "keyword2"],
    "Category": "AI Technology",
    "TL;DR": ["Point 1", "Point 2", "Point 3"]
}
```

### 5. QUALITY SELF-CHECK
```
⚠️ QUALITY SELF-CHECK:
1. ✅ Did I cite 3-5 different sources?
2. ✅ Are all claims backed by citations?
3. ✅ Did I include specific data (%, numbers)?
4. ✅ Did I note limitations?
5. ✅ Is the language journalistic (not academic)?
6. ✅ Is the References section complete with URLs from backlog?
```

### 6. CLEAN OUTPUT RULES
```
YOUR OUTPUT = PURE JSON. NOTHING ELSE.

FORBIDDEN IN OUTPUT:
❌ "Final Answer:"
❌ "The final answer is..."
❌ Any meta-commentary
❌ Any thought process
```
