from typing import Optional
from crewai.tools import BaseTool
from backlog_manager import log_backlog_item
from .reference_registry import log_reference

class BacklogTool(BaseTool):
    name: str = "Log Research Step"
    description: str = """
    Logs a research step or finding to the agent's backlog.
    Useful for tracking what has been researched and building a knowledge graph later.
    
    Args:
        action: The type of action (e.g., "SEARCH", "READ_ARTICLE", "ANALYZE_DATA").
        description: A brief description of what was done or found.
        source_url: (Optional) The URL of the source if applicable.
        topic: The main topic being researched (e.g., "Medical AI", "GPT-5").
    """
    
    def _run(self, action: str, description: str, topic: str = "General", source_url: Optional[str] = None) -> str:
        """Execute the tool."""
        log_backlog_item("Researcher", topic, action, description, source_url or None)
        # Register reference if URL provided
        if source_url:
            try:
                log_reference(source="search", url=source_url, title=description)
            except Exception:
                pass
        return f"Logged step: {action} - {description}"

backlog_tool = BacklogTool()
