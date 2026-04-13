from typing import List, Dict
from crewai.tools import BaseTool
from backlog_manager import get_backlog_for_topic

class ReadBacklogTool(BaseTool):
    name: str = "Read Research Backlog"
    description: str = """
    Retrieves the list of verified sources and research findings from the backlog for a given topic.
    Use this BEFORE writing your References section to ensure every citation is accurate and based on actual research.
    Returns a list of items with 'action', 'description', and 'source_url'.
    
    Args:
        topic: The main topic to retrieve backlog items for.
    """
    
    def _run(self, topic: str) -> str:
        """Execute the tool."""
        items = get_backlog_for_topic(topic)
        
        if not items:
            return f"No backlog items found for topic: {topic}. Please verify the topic name."
            
        result = f"Found {len(items)} research items for '{topic}':\n\n"
        
        # Filter for items with URLs first, as they are most important for citations
        sources = [item for item in items if item.get('source_url')]
        others = [item for item in items if not item.get('source_url')]
        
        if sources:
            result += "--- VERIFIED SOURCES (Use these for citations) ---\n"
            for i, item in enumerate(sources, 1):
                result += f"{i}. {item.get('description', 'No description')}\n"
                result += f"   URL: {item.get('source_url')}\n"
                result += f"   Action: {item.get('action')}\n\n"
        
        if others:
            result += "--- OTHER FINDINGS ---\n"
            for i, item in enumerate(others, 1):
                result += f"- {item.get('description')}\n"
        
        return result

read_backlog_tool = ReadBacklogTool()
