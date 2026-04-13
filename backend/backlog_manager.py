import json
import os
from datetime import datetime
from typing import List, Dict, Optional

BACKLOG_FILE = "agent_backlogs.json"

def load_backlogs() -> Dict:
    if not os.path.exists(BACKLOG_FILE):
        return {}
    try:
        with open(BACKLOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Error loading backlogs: {e}")
        return {}

def save_backlogs(backlogs: Dict):
    try:
        with open(BACKLOG_FILE, "w", encoding="utf-8") as f:
            json.dump(backlogs, f, indent=4)
    except Exception as e:
        print(f"❌ Error saving backlogs: {e}")

def log_backlog_item(agent_role: str, topic: str, action: str, description: str, source_url: Optional[str] = None):
    """
    Logs a research step/backlog item for a specific agent and topic.
    """
    backlogs = load_backlogs()
    
    # Create key based on topic (since agents might change, but topic is constant for the run)
    # Or use agent_role + topic. Let's use topic as the primary key for simplicity in this context, 
    # or better, a composite key if needed. For now, topic is unique enough per run usually.
    # Actually, let's use a run_id if possible, but topic is good.
    
    key = topic.replace(" ", "_").lower()
    
    if key not in backlogs:
        backlogs[key] = {
            "topic": topic,
            "agent_role": agent_role,
            "created_at": datetime.now().isoformat(),
            "items": []
        }
    
    item = {
        "id": len(backlogs[key]["items"]) + 1,
        "timestamp": datetime.now().isoformat(),
        "action": action, # e.g., "SEARCH", "READ", "ANALYZE"
        "description": description,
        "source_url": source_url,
        "status": "COMPLETED" # Assumed completed when logged
    }
    
    backlogs[key]["items"].append(item)
    save_backlogs(backlogs)
    print(f"📋 Backlog item logged for {topic}: {action}")

def get_backlog_for_topic(topic: str) -> List[Dict]:
    backlogs = load_backlogs()
    normalized_topic = topic.replace(" ", "_").lower()
    
    # 1. Try exact match
    if normalized_topic in backlogs:
        print(f"✅ Found exact backlog match for '{topic}'")
        return backlogs[normalized_topic]["items"]
        
    # 2. Try partial match (if topic is substring of key or vice versa)
    for key, data in backlogs.items():
        if normalized_topic in key or key in normalized_topic:
            print(f"⚠️ Found partial backlog match: '{key}' for requested '{topic}'")
            return data["items"]
            
    # 3. Try 'General' fallback
    if "general" in backlogs and backlogs["general"]["items"]:
        print(f"⚠️ Using 'General' backlog fallback for '{topic}'")
        return backlogs["general"]["items"]
        
    # 4. Fallback: Get the most recently modified backlog
    # This assumes the KG generation happens right after the research
    if backlogs:
        # Sort by created_at or find latest item timestamp
        latest_key = None
        latest_time = ""
        
        for key, data in backlogs.items():
            # Check creation time
            if data.get("created_at", "") > latest_time:
                latest_time = data["created_at"]
                latest_key = key
                
            # Check last item time if available
            if data.get("items"):
                last_item_time = data["items"][-1].get("timestamp", "")
                if last_item_time > latest_time:
                    latest_time = last_item_time
                    latest_key = key
        
        if latest_key:
            print(f"⚠️ Fallback to latest active backlog: '{latest_key}' for '{topic}'")
            return backlogs[latest_key]["items"]

    print(f"❌ No backlog found for '{topic}'")
    return []

def clear_backlogs():
    if os.path.exists(BACKLOG_FILE):
        os.remove(BACKLOG_FILE)
