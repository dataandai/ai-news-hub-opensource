"""
Real-time Agent Activity Monitoring
Tracks agent status and browsing activity for live dashboard updates.
"""
from datetime import datetime
from typing import Dict, List, Optional
from threading import Lock

class AgentMonitor:
    """
    Global singleton for tracking agent activity in real-time.
    Thread-safe for concurrent agent execution.
    """
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.agent_statuses: Dict[str, Dict] = {}
        self.agent_activities: Dict[str, List[Dict]] = {}
        self._initialized = True
    
    def set_agent_status(
        self, 
        agent_name: str, 
        status: str, 
        message: str = "",
        details: Optional[Dict] = None
    ):
        """
        Update agent status.
        
        Args:
            agent_name: Name of the agent (e.g., "Medical AI Crew")
            status: Status string ("working", "idle", "error", "rate_limited")
            message: Human-readable status message
            details: Optional additional metadata
        """
        with self._lock:
            self.agent_statuses[agent_name] = {
                "status": status,
                "message": message,
                "last_update": datetime.utcnow().isoformat(),
                "details": details or {}
            }
            print(f"📊 Agent Status Update: {agent_name} → {status} ({message})")
    
    def log_agent_activity(
        self, 
        agent_name: str, 
        site: str, 
        action: str = "visiting"
    ):
        """
        Log which site an agent is currently visiting.
        
        Args:
            agent_name: Name of the agent
            site: Website domain (e.g., "pubmed.gov", "reuters.com")
            action: Action type ("searching", "fetching", "scraping")
        """
        with self._lock:
            if agent_name not in self.agent_activities:
                self.agent_activities[agent_name] = []
            
            activity = {
                "site": site,
                "action": action,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.agent_activities[agent_name].insert(0, activity)
            
            # Keep only last 20 activities per agent
            self.agent_activities[agent_name] = self.agent_activities[agent_name][:20]
            
            print(f"🌐 Agent Activity: {agent_name} → {action} {site}")
    
    def get_all_statuses(self) -> Dict[str, Dict]:
        """Return current status of all agents."""
        with self._lock:
            return dict(self.agent_statuses)
    
    def get_all_activities(self) -> Dict[str, List[Dict]]:
        """Return recent activities of all agents."""
        with self._lock:
            return {
                agent: activities[:10]  # Return only last 10 for API
                for agent, activities in self.agent_activities.items()
            }
    
    def get_agent_status(self, agent_name: str) -> Optional[Dict]:
        """Get status of a specific agent."""
        with self._lock:
            return self.agent_statuses.get(agent_name)
    
    def clear_agent_data(self, agent_name: str):
        """Clear all data for a specific agent."""
        with self._lock:
            self.agent_statuses.pop(agent_name, None)
            self.agent_activities.pop(agent_name, None)
    
    def is_agent_working(self, agent_name: str) -> bool:
        """Check if agent is currently in 'working' status."""
        status = self.get_agent_status(agent_name)
        return status and status.get("status") == "working"

# Global singleton instance
agent_monitor = AgentMonitor()
