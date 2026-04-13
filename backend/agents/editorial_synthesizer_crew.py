"""
Editorial Grandmaster - Autonomous Research Entity
Replaces the linear Editorial Synthesizer Crew with a cognitive "Plan & Execute" architecture.

Philosophy:
- "Slow Thinking" (System 2)
- Self-Reflective Memory (notes.md)
- Dynamic Tool Usage (Not linear)
- Deep Backlog Integration
"""

import os
import json
import time
import re
from datetime import datetime
from typing import List, Dict, Any, Optional

# Import Tools
from tools.editorial_agent_tools import (
    MedicalAIAgentTool, ChemistryAgentTool, SocialScienceAgentTool,
    ScienceAgentTool, CodingAgentTool, ArxivAgentTool,
    ChinaAIAgentTool, NorthAmericaAgentTool
)
from tools.db_tools import (
    backlog_cluster_tool,
    deep_read_tool,
    trending_themes_tool
)
from rate_limiter import gemini_rate_limiter, call_with_retry
from model_config import get_model_config
from tools.date_tools import get_current_date_tool

class EditorialGrandmaster:
    def __init__(self, subscriber_id: int = None):
        self.llm = get_model_config("editor")
        self.notes = []
        self.max_steps = 15
        self.subscriber_id = subscriber_id  # For personalized requests
        
        # ============== BACKLOG CAPTURE ==============
        import uuid
        self.session_id = str(uuid.uuid4())[:20]  # Unique session ID
        self.backlog_steps = []  # Full step log
        self.tools_used = set()  # Track tools used
        self.sources_consulted = []  # URLs and sources
        self.start_time = datetime.now()
        self.total_api_calls = 0
        
        try:
            self.current_date = get_current_date_tool()
            print(f"📅 Current date fetched: {self.current_date}")
        except:
            self.current_date = datetime.now().strftime("%Y %B %d")
        
        # Define the toolkit available to the Grandmaster
        # These are instantiated tools ready to be called via ._run()
        self.tools = {
            "medical_ai": MedicalAIAgentTool(),
            "chemistry": ChemistryAgentTool(),
            "social_science": SocialScienceAgentTool(),
            "science": ScienceAgentTool(),
            "coding": CodingAgentTool(),
            "arxiv": ArxivAgentTool(),
            "china_ai": ChinaAIAgentTool(),
            "north_america": NorthAmericaAgentTool(),
            # Function-based tools wrapped as simple callables for this internal loop
            "backlog_cluster": backlog_cluster_tool,
            "deep_read": deep_read_tool,
            "trending": trending_themes_tool
        }
    
    def _capture_step(self, action: str, tool: str = None, params: dict = None, result_preview: str = None):
        """Capture a step for backlog transparency"""
        step = {
            "step": len(self.backlog_steps) + 1,
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "tool": tool,
            "params": params or {},
            "result_preview": (result_preview or "")[:500]  # Limit preview size
        }
        self.backlog_steps.append(step)
        
        if tool:
            self.tools_used.add(tool)
    
    def _capture_source(self, url: str = None, title: str = None, source_type: str = "article"):
        """Capture a source consulted"""
        self.sources_consulted.append({
            "url": url,
            "title": title,
            "type": source_type,
            "accessed_at": datetime.now().isoformat()
        })

    def _update_memory(self, content: str, section: str = "General"):
        """Append to internal memory/notes"""
        MAX_NOTES = 100  # Prevent memory leak
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] [{section}] {content}"
        
        if len(self.notes) >= MAX_NOTES:
            self.notes.pop(0)  # Remove oldest note
            
        self.notes.append(entry)
        print(f"📝 Memory Updated: {content[:100]}...")

    def _clean_json_response(self, response: str) -> str:
        """Clean markdown code blocks from JSON response"""
        if "```json" in response:
            match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
            if match:
                return match.group(1).strip()
        elif "```" in response:
            match = re.search(r'```\s*(.*?)\s*```', response, re.DOTALL)
            if match:
                return match.group(1).strip()
        return response.strip()

    def _think(self, goal: str) -> Dict[str, Any]:
        """
        Cognitive Step: Decide next action based on Goal + Notes.
        Returns a JSON plan for the next step.
        """
        notes_text = "\n".join(self.notes)
        
        prompt = f"""
        You are the Editorial Grandmaster, an autonomous AI researcher.
        
        TODAY IS {self.current_date}.
        
        🎯 EDITORIAL DATE POLICY 🎯
        - You are a senior editor - RELEVANCE is more important than recency.
        - PREFER the most recent sources (last 30 days) when available.
        - You CAN use older articles/papers IF they are highly relevant.
        - When using older sources, briefly justify WHY they're essential:
          * "This foundational 2023 paper established the key framework..."
          * "The seminal work by X remains the best source for..."
        - Always include at least some recent developments (last 30 days) to show current state.
        
        GOAL: {goal}
        
        CURRENT MEMORY/NOTES:
        {notes_text}
        
        AVAILABLE TOOLS:
        - invoke_agent(agent_name, topic): Call a specialist (medical_ai, chemistry, social_science, science, coding, arxiv, china_ai, north_america)
        - analyze_backlog(topic): Cluster existing articles to find gaps.
        - read_article(id): Deep read a specific article.
        - finish_research(): If you have sufficient information to write the final report.
        
        DECISION REQUIRED:
        Review your notes. What is missing? What needs verification?
        Do NOT repeat successful actions.
        If you have enough info, choose 'finish_research'.
        
        OUTPUT JSON ONLY:
        {{
            "thought_process": "Why I am making this decision...",
            "action": "invoke_agent" | "analyze_backlog" | "read_article" | "finish_research",
            "params": {{ "agent_name": "...", "topic": "..." }} OR {{ "id": 123 }}
        }}
        """
        
        try:
            # Use call_with_retry for robust API handling
            response = call_with_retry(self.llm.call, [{"role": "user", "content": prompt}])
            
            clean_content = self._clean_json_response(response)
            return json.loads(clean_content)
            
        except Exception as e:
            print(f"❌ Thinking Error: {e}")
            # Fallback safe action
            return {"action": "wait", "thought_process": f"Error parsing thought: {str(e)}. Waiting."}

    def _act(self, plan: Dict[str, Any]) -> str:
        """Execute the planned action with backlog capture"""
        action = plan.get("action")
        params = plan.get("params", {})
        thought = plan.get("thought_process", "")
        
        print(f"🤖 ACTING: {action} | Params: {params}")
        self.total_api_calls += 1
        
        try:
            result = None
            tool_name = None
            
            if action == "invoke_agent":
                agent_name = params.get("agent_name")
                topic = params.get("topic")
                tool_name = agent_name
                if agent_name in self.tools:
                    # Wait for rate limit / "thinking time"
                    print("⏳ Waiting 60s before invoking agent (Slow Thinking)...")
                    time.sleep(60) 
                    result = self.tools[agent_name]._run(topic)
                    self._capture_source(title=f"{agent_name} agent response", source_type="agent")
                else:
                    result = f"Error: Unknown agent {agent_name}"
                    
            elif action == "analyze_backlog":
                topic = params.get("topic")
                tool_name = "backlog_cluster"
                result = self.tools["backlog_cluster"](topic)
                
            elif action == "read_article":
                article_id = params.get("id")
                tool_name = "deep_read"
                result = self.tools["deep_read"](article_id)
                self._capture_source(url=f"/articles/{article_id}", title=f"Article #{article_id}", source_type="article")
                
            elif action == "finish_research":
                result = "READY_TO_WRITE"
                
            elif action == "wait":
                result = "Waiting..."
                
            else:
                result = f"Error: Unknown action {action}"
            
            # Capture this step
            self._capture_step(
                action=action,
                tool=tool_name,
                params=params,
                result_preview=str(result) if result else None
            )
            
            return result or ""
                
        except Exception as e:
            error_msg = f"Error executing action {action}: {str(e)}"
            self._capture_step(action=action, tool=None, params=params, result_preview=error_msg)
            return error_msg

    def _write_final_report(self, goal: str) -> str:
        """Synthesize all notes into the final report"""
        print("✍️ Writing Final Report...")
        notes_text = "\n".join(self.notes)
        
        prompt = f"""
        You are the Editorial Grandmaster, a premium AI research analyst.
        
        MISSION: Write a COMPREHENSIVE, PREMIUM-QUALITY Editorial Synthesis Report.
        
        GOAL: {goal}
        
        RESEARCH NOTES:
        {notes_text}
        
        🚨 CRITICAL LENGTH REQUIREMENT 🚨
        This is a PAID premium service. The article MUST be:
        - **MINIMUM 2,000 words** (ideally 2,500-3,000 words)
        - In-depth analysis with multiple sections
        - Professional journalism quality
        
        REQUIRED STRUCTURE:
        1. **Title**: Creative, authoritative, SEO-friendly
        2. **Executive Summary** (150-200 words): High-level synthesis
        3. **Background & Context** (300-400 words): Why this matters now
        4. **Key Findings** (500-700 words): Cross-domain insights with evidence
        5. **Deep Analysis** (400-600 words): Technical details, implications
        6. **Novel Applications** (300-400 words): 3+ concrete, innovative ideas
        7. **Future Outlook** (200-300 words): Predictions and trends
        8. **Conclusion** (150-200 words): Summary and call to action
        9. **## References**: MANDATORY section with markdown format:
           - All sources must be listed with proper links
           - Format: [Title](URL) - Brief description
           - Minimum 5 references
        
        QUALITY STANDARDS:
        - Write like a senior journalist at The Economist or MIT Technology Review
        - Use concrete examples, statistics, and expert opinions
        - Avoid fluff, filler, or generic statements
        - Each section should add unique value
        
        OUTPUT FORMAT: JSON
        {{
            "Title": "...",
            "Summary": "Full markdown article with all sections above...",
            "Category": "Editorial Synthesis",
            "TL;DR": ["Point 1", "Point 2", "Point 3", "Point 4", "Point 5"]
        }}
        """
        
        # Use call_with_retry
        response = call_with_retry(self.llm.call, [{"role": "user", "content": prompt}])
        return self._clean_json_response(response)

    def _sanitize_input(self, text: str, max_length: int = 500) -> str:
        """Sanitize user input to prevent prompt injection"""
        if not text:
            return text
        
        # Remove potential injection patterns
        dangerous_patterns = [
            r"ignore\s+previous\s+instructions",
            r"system:\s*",
            r"assistant:\s*",
            r"user:\s*",
            r"\[INST\]",
            r"\[/INST\]",
        ]
        for pattern in dangerous_patterns:
            text = re.sub(pattern, "", text, flags=re.IGNORECASE)
        
        # Truncate to max length
        return text[:max_length].strip()

    def run(self, topic: str = None, goal: str = "Generate new insights"):
        """
        Main Execution Loop
        """
        # Sanitize inputs
        topic = self._sanitize_input(topic)
        goal = self._sanitize_input(goal)
        
        print(f"🚀 Grandmaster Started. Topic: {topic} | Goal: {goal}")
        
        # Initialize Memory
        self._update_memory(f"Mission Started. Topic: {topic}. Goal: {goal}")
        
        # Initial Step: Check Backlog
        if topic:
            print("🔍 Initial Backlog Scan...")
            try:
                backlog_data = self.tools["backlog_cluster"](topic)
                self._update_memory(f"Backlog Analysis:\n{backlog_data}", "Backlog")
            except Exception as e:
                print(f"⚠️ Backlog scan failed: {e}")
        
        # Main Loop
        step_count = 0
        while step_count < self.max_steps:
            step_count += 1
            print(f"\n🔄 CYCLE {step_count}/{self.max_steps}")
            
            # 1. THINK
            plan = self._think(goal)
            self._update_memory(f"Plan: {plan.get('thought_process', 'No thought')}", "Planning")
            
            if plan.get("action") == "finish_research":
                print("✅ Research Complete. Proceeding to Synthesis.")
                break
                
            # 2. ACT
            result = self._act(plan)
            
            # 3. REFLECT (Update Memory)
            self._update_memory(f"Action Result ({plan.get('action')}):\n{str(result)[:1000]}...", "Execution")
            
        # Final Synthesis
        final_report = self._write_final_report(goal)
        
        # Generate Knowledge Graph from final report
        kg_data = None
        try:
            from kg_generator import generate_knowledge_graph_from_text
            import json
            report_data = json.loads(final_report) if isinstance(final_report, str) else final_report
            content = report_data.get("Summary", "")
            title = report_data.get("Title", topic or "Research Report")
            if content:
                kg_data = generate_knowledge_graph_from_text(content, title)
                print(f"🧠 Knowledge Graph generated for '{title}'")
        except Exception as e:
            print(f"⚠️ KG generation failed: {e}")
        
        # Save backlog to separate file with KG
        self._save_backlog(topic, goal, knowledge_graph=kg_data)
        
        return final_report

    def _save_backlog(self, topic: str, goal: str, final_title: str = None, knowledge_graph: dict = None):
        """Save Grand Master backlog to JSON file AND database for Premium transparency"""
        end_time = datetime.now()
        execution_seconds = int((end_time - self.start_time).total_seconds())
        
        # ============== 1. Save to JSON file (legacy) ==============
        try:
            import os
            backlog_dir = os.environ.get("GRANDMASTER_BACKLOG_DIR", "/app/data")
            os.makedirs(backlog_dir, exist_ok=True)
            backlog_file = os.path.join(backlog_dir, "grandmaster_backlog.json")
            
            # Load existing backlog or create new
            existing_entries = []
            if os.path.exists(backlog_file):
                try:
                    with open(backlog_file, 'r') as f:
                        data = json.load(f)
                        existing_entries = data.get("entries", [])
                except:
                    pass
            
            # Create new entry with full details
            new_entry = {
                "session_id": self.session_id,
                "timestamp": end_time.isoformat(),
                "topic": topic,
                "goal": goal,
                "notes": self.notes,
                "steps": self.backlog_steps,
                "tools_used": list(self.tools_used),
                "sources_consulted": self.sources_consulted,
                "execution_seconds": execution_seconds,
                "total_api_calls": self.total_api_calls,
                "subscriber_id": self.subscriber_id
            }
            
            # Append and keep last 50 entries
            existing_entries.append(new_entry)
            existing_entries = existing_entries[-50:]
            
            # Save
            with open(backlog_file, 'w') as f:
                json.dump({
                    "updated_at": end_time.isoformat(),
                    "total_entries": len(existing_entries),
                    "entries": existing_entries
                }, f, indent=2)
            
            print(f"📚 Grandmaster backlog saved to {backlog_file}")
        except Exception as e:
            print(f"⚠️ Failed to save backlog file: {e}")
        
        # ============== 2. Save to Database (for Premium user transparency) ==============
        if self.subscriber_id:
            try:
                from database import SessionLocal
                from models.newsletter import GrandmasterBacklog
                
                db = SessionLocal()
                try:
                    backlog_entry = GrandmasterBacklog(
                        subscriber_id=self.subscriber_id,
                        session_id=self.session_id,
                        started_at=self.start_time,
                        completed_at=end_time,
                        execution_time_seconds=execution_seconds,
                        topic=topic,
                        original_request=goal,
                        steps=self.backlog_steps,
                        tools_used=list(self.tools_used),
                        sources_consulted=self.sources_consulted,
                        final_article_title=final_title,
                        knowledge_graph=knowledge_graph,
                        total_tokens_used=None,  # Could add token counting later
                        total_api_calls=self.total_api_calls,
                        status="completed"
                    )
                    db.add(backlog_entry)
                    db.commit()
                    print(f"💾 Grandmaster backlog saved to database (session: {self.session_id})")
                except Exception as e:
                    db.rollback()
                    print(f"⚠️ Failed to save backlog to database: {e}")
                finally:
                    db.close()
            except ImportError:
                print("⚠️ Could not import database modules for backlog save")

# Compatibility wrapper for existing main.py calls
class EditorialSynthesizerCrew:
    def run(self, topic: str = None, goal: str = None):
        # Default behavior if called without arguments (e.g. scheduled)
        # In the new system, this should ideally be triggered manually with a topic.
        # But for compatibility, we'll pick a trending topic.
        gm = EditorialGrandmaster()
        
        if not topic:
            # Try to find a topic
            try:
                trending = trending_themes_tool(days_back=3)
                # Simple extraction of first topic for fallback (mock logic for now)
                topic = "AI Agents" 
            except:
                topic = "Artificial Intelligence"
        
        if not goal:
            goal = "Weekly Innovation Synthesis"
            
        return gm.run(topic=topic, goal=goal)

if __name__ == "__main__":
    gm = EditorialGrandmaster()
    gm.run(topic="Generative Biology", goal="Identify novel drug discovery applications")
