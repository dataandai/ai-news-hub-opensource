"""
Agent Personas Configuration

Maps agent categories/sources to their personified names and signatures.
Each agent signs their articles with their name + "Professional AI Agent".
"""

# Agent Name Mapping: category/source -> (Agent Name, Role, Avatar)
AGENT_PERSONAS = {
    # Medical
    "Medical Science": ("Dr. Sarah Chen", "Medical AI Research Specialist", "🩺"),
    "Medical": ("Dr. Sarah Chen", "Medical AI Research Specialist", "🩺"),
    "Medical AI": ("Dr. Sarah Chen", "Medical AI Research Specialist", "🩺"),
    
    # Coding
    "Coding": ("Marcus Tech", "AI Developer Reporter", "💻"),
    "AI Technology": ("Marcus Tech", "AI Developer Reporter", "💻"),
    
    # Science
    "Science": ("Dr. Elena Volkov", "AI Research Reporter", "🔬"),
    "Research": ("Dr. Elena Volkov", "AI Research Reporter", "🔬"),
    "arXiv": ("Dr. Elena Volkov", "AI Research Reporter", "🔬"),
    
    # Business
    "Business": ("James Morgan", "AI Business Analyst", "📊"),
    "Business AI": ("James Morgan", "AI Business Analyst", "📊"),
    
    # China
    "China AI": ("李明 (Li Ming)", "China AI Specialist", "🐉"),
    "China": ("李明 (Li Ming)", "China AI Specialist", "🐉"),
    
    # North America
    "North America": ("Alex Thompson", "North American AI Research Scout", "🗽"),
    "North America AI": ("Alex Thompson", "North American AI Research Scout", "🗽"),
    
    # Chemistry
    "Chemistry": ("Dr. Rebecca Hayes", "Chemistry AI Research Specialist", "⚗️"),
    "Chemistry AI": ("Dr. Rebecca Hayes", "Chemistry AI Research Specialist", "⚗️"),
    
    # Social Science
    "Social Science": ("Dr. Maya Patel", "Social Science Research Specialist", "🧠"),
    
    # Editorial
    "Editorial": ("Maxwell Sterling", "Editor-in-Chief", "👔"),
    "Editorial Synthesis": ("The Grand Synthesizer", "Editorial Synthesizer", "✨"),
    
    # Insights
    "Insights": ("Alex Scout", "AI Trend Analyst", "🔍"),
    
    # Default
    "default": ("AI News Team", "Professional AI Agent", "🤖"),
}


def get_agent_signature(category: str) -> str:
    """
    Returns the full signature for an agent based on article category.
    Format: "Name - Professional AI Agent"
    """
    persona = AGENT_PERSONAS.get(category, AGENT_PERSONAS["default"])
    name, role, _ = persona
    return f"{name} - Professional AI Agent"


def get_agent_info(category: str) -> dict:
    """
    Returns full agent info for a category.
    """
    persona = AGENT_PERSONAS.get(category, AGENT_PERSONAS["default"])
    name, role, avatar = persona
    return {
        "name": name,
        "role": role,
        "avatar": avatar,
        "signature": f"{name} - Professional AI Agent"
    }


# Shortcut for quick access
def get_author_for_category(category: str) -> str:
    """Get author name with Professional AI Agent suffix."""
    return get_agent_signature(category)
