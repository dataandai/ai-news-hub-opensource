import logging
import threading
import json
import os
from datetime import datetime
from typing import Optional, Dict, Any, Set

logger = logging.getLogger(__name__)

# Agent states file path
AGENT_STATES_FILE = os.environ.get("AGENT_STATES_FILE", "/app/data/agent_states.json")

class SchedulerManager:
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(SchedulerManager, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._initialized = True
        self._system_locked = False
        self._lock_reason = None
        self._lock_owner = None
        self._lock_timestamp = None
        self._scheduler = None  # Reference to APScheduler
        self._disabled_agents: Set[str] = set()  # Track disabled agents
        self._scheduler_paused = False  # Global scheduler pause state
        
        # Load persisted agent states
        self._load_agent_states()
        
        logger.info("SchedulerManager initialized")

    def _load_agent_states(self):
        """Load agent states from JSON file"""
        try:
            if os.path.exists(AGENT_STATES_FILE):
                with open(AGENT_STATES_FILE, 'r') as f:
                    data = json.load(f)
                    self._disabled_agents = set(data.get("disabled_agents", []))
                    self._scheduler_paused = data.get("scheduler_paused", False)
                logger.info(f"Loaded agent states: {len(self._disabled_agents)} disabled agents")
        except Exception as e:
            logger.warning(f"Could not load agent states: {e}")

    def _save_agent_states(self):
        """Save agent states to JSON file"""
        try:
            os.makedirs(os.path.dirname(AGENT_STATES_FILE), exist_ok=True)
            with open(AGENT_STATES_FILE, 'w') as f:
                json.dump({
                    "disabled_agents": list(self._disabled_agents),
                    "scheduler_paused": self._scheduler_paused,
                    "updated_at": datetime.now().isoformat()
                }, f, indent=2)
            logger.info(f"Saved agent states to {AGENT_STATES_FILE}")
        except Exception as e:
            logger.error(f"Could not save agent states: {e}")

    def disable_agent(self, agent_id: str) -> bool:
        """Disable a specific agent"""
        with self._lock:
            self._disabled_agents.add(agent_id)
            self._save_agent_states()
            logger.info(f"Agent DISABLED: {agent_id}")
            return True

    def enable_agent(self, agent_id: str) -> bool:
        """Enable a specific agent"""
        with self._lock:
            self._disabled_agents.discard(agent_id)
            self._save_agent_states()
            logger.info(f"Agent ENABLED: {agent_id}")
            return True

    def is_agent_enabled(self, agent_id: str) -> bool:
        """Check if an agent is enabled"""
        # If scheduler is globally paused, all agents are effectively disabled
        if self._scheduler_paused:
            return False
        return agent_id not in self._disabled_agents

    def pause_scheduler(self) -> bool:
        """Globally pause all scheduled jobs"""
        with self._lock:
            self._scheduler_paused = True
            if self._scheduler and hasattr(self._scheduler, 'pause'):
                try:
                    self._scheduler.pause()
                except Exception as e:
                    logger.warning(f"Could not pause scheduler: {e}")
            self._save_agent_states()
            logger.info("Scheduler PAUSED globally")
            return True

    def resume_scheduler(self) -> bool:
        """Resume all scheduled jobs"""
        with self._lock:
            self._scheduler_paused = False
            if self._scheduler and hasattr(self._scheduler, 'resume'):
                try:
                    self._scheduler.resume()
                except Exception as e:
                    logger.warning(f"Could not resume scheduler: {e}")
            self._save_agent_states()
            logger.info("Scheduler RESUMED")
            return True

    def set_scheduler(self, scheduler):
        """Set the APScheduler instance"""
        self._scheduler = scheduler
        # Apply saved pause state
        if self._scheduler_paused and self._scheduler:
            try:
                self._scheduler.pause()
                logger.info("Applied saved scheduler pause state")
            except Exception as e:
                logger.warning(f"Could not apply pause state: {e}")

    def acquire_lock(self, owner: str, reason: str) -> bool:
        """
        Acquire global system lock.
        Returns True if successful, False if already locked.
        """
        with self._lock:
            if self._system_locked:
                if self._lock_owner == owner:
                    return True  # Already owned by this owner
                logger.warning(f"Lock acquisition failed. Currently locked by: {self._lock_owner}")
                return False
            
            self._system_locked = True
            self._lock_owner = owner
            self._lock_reason = reason
            self._lock_timestamp = datetime.now()
            
            # Pause scheduler if available
            if self._scheduler and hasattr(self._scheduler, 'running') and self._scheduler.running:
                logger.info("Pausing APScheduler due to system lock")
                self._scheduler.pause()
                
            logger.info(f"System LOCKED by {owner}: {reason}")
            return True

    def release_lock(self, owner: str) -> bool:
        """
        Release global system lock.
        Returns True if successful, False if not locked or wrong owner.
        """
        with self._lock:
            if not self._system_locked:
                return True
            
            if self._lock_owner != owner and owner != "ADMIN_OVERRIDE":
                logger.warning(f"Lock release failed. Owner mismatch: {owner} vs {self._lock_owner}")
                return False
            
            self._system_locked = False
            self._lock_owner = None
            self._lock_reason = None
            self._lock_timestamp = None
            
            # Resume scheduler if available and not globally paused
            if self._scheduler and not self._scheduler_paused:
                if hasattr(self._scheduler, 'running') and self._scheduler.running:
                    logger.info("Resuming APScheduler")
                    self._scheduler.resume()
                
            logger.info(f"System UNLOCKED by {owner}")
            return True

    def is_locked(self) -> bool:
        """Check if system is locked"""
        return self._system_locked

    def get_status(self) -> Dict[str, Any]:
        """Get current lock status"""
        scheduler_running = False
        scheduler_paused = self._scheduler_paused
        
        if self._scheduler:
            scheduler_running = getattr(self._scheduler, 'running', False)
        
        return {
            "locked": self._system_locked,
            "owner": self._lock_owner,
            "reason": self._lock_reason,
            "timestamp": self._lock_timestamp.isoformat() if self._lock_timestamp else None,
            "scheduler_running": scheduler_running,
            "scheduler_paused": scheduler_paused
        }

    def get_scheduler_info(self) -> Dict[str, Any]:
        """Get detailed scheduler information for admin dashboard"""
        jobs_info = []
        
        if self._scheduler:
            try:
                for job in self._scheduler.get_jobs():
                    next_run = job.next_run_time
                    agent_id = job.id
                    jobs_info.append({
                        "id": agent_id,
                        "name": job.name or job.id,
                        "next_run": next_run.isoformat() if next_run else None,
                        "trigger": str(job.trigger),
                        "enabled": self.is_agent_enabled(agent_id),
                    })
            except Exception as e:
                logger.warning(f"Error getting scheduler jobs: {e}")
        
        return {
            "jobs": jobs_info,
            "total_jobs": len(jobs_info),
            "scheduler_running": getattr(self._scheduler, 'running', False) if self._scheduler else False,
            "scheduler_paused": self._scheduler_paused,
            "disabled_agents": list(self._disabled_agents)
        }

# Global instance
scheduler_manager = SchedulerManager()

