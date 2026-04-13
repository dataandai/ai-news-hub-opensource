# Implementation Plan: Web‑Search Reference Handling

## Goal
Enable the system to capture, de‑duplicate, and prioritize references from **all** research tools (web search, arXiv, specialist agents) while enforcing a **max of 20** references per article. Only trusted domains (e.g. `nvidia.com`, `bloomberg.com`) are kept for generic web results.

## Components
1. **ReferenceRegistry (backend/tools/reference_registry.py)**
   - Central JSON store (`reference_registry.json`).
   - `log_reference(source, url, title="", extra=None)` – dedupes, strips query strings/fragments, applies domain whitelist for `search` source, assigns priority.
   - `get_ordered_references()` – returns list sorted by priority (1 = peer‑reviewed, 2 = specialist, 3 = generic web) and trimmed to `MAX_REFERENCES = 20`.
   - Configurable whitelist via env var `ALLOWED_WEB_DOMAINS` (comma‑separated).
2. **Patch `search_tools.py`**
   - After each DuckDuckGo result, call `log_reference(source="search", url=link, title=title)`.
   - Respect whitelist – ignore disallowed domains.
3. **Patch `arxiv_tools.py`** (already logs via `log_reference` – add call after each article is built).
4. **Patch `backlog_tool.py`** (already logs, ensure it also forwards to `ReferenceRegistry` for consistency).
5. **Writer Adjustments (`custom_research_crew._create_writing_task`)**
   - Before composing the article, fetch `ReferenceRegistry.get_ordered_references()`.
   - Append only the first 20 entries to the `## Sources` section (numbered list).
   - Ensure the writer does **not** embed inline links; citations are textual (e.g. “according to NVIDIA’s research blog”).
6. **Verification & Tests**
   - Unit test for `ReferenceRegistry` (deduplication, domain filtering, priority ordering, max‑limit).
   - End‑to‑end run of `CustomResearchCrew` on a topic that triggers both web and arXiv searches; inspect the generated `## Sources` list.
   - Confirm that disallowed domains are omitted and that the list never exceeds 20 items.

## Verification Plan
- **Automated**: run `pytest backend/tests/reference_registry_test.py` (to be added) checking the JSON file after simulated logs.
- **Manual**: trigger a Grand Master run, open the article in the admin UI, verify the Sources list meets the criteria.

## Deployment Steps
1. Add `reference_registry.py`.
2. Modify `search_tools.py`, `arxiv_tools.py`, `backlog_tool.py` to import and use the registry.
3. Update `custom_research_crew.py` writer task to pull ordered references.
4. Commit changes, `scp` to server, restart `ai-news-backend` container.
5. Run verification suite.

---
**User Review Required**
- Confirm the whitelist domains (`nvidia.com`, `bloomberg.com`, etc.) are sufficient or provide additional ones.
- Approve the max‑reference limit of **20**.
- Approve the priority order (arXiv > specialist > generic web).
