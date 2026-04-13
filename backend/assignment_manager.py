import json
import os
from datetime import datetime

ASSIGNMENTS_FILE = "daily_assignments.json"

def save_assignments(assignments: dict):
    """
    Saves the Editor-in-Chief's assignments to a JSON file.
    Structure expected:
    {
        "date": "2025-11-25",
        "medical_ai": "...",
        "chemistry": "...",
        "social_science": "...",
        "science": "...",
        "coding": "...",
        "arxiv": "...",
        "china": "...",
        "north_america": "..."
    }
    """
    # Add timestamp and enforce today's date
    assignments["updated_at"] = datetime.now().isoformat()
    assignments["date"] = datetime.now().strftime("%Y-%m-%d")
    
    with open(ASSIGNMENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(assignments, f, indent=4)
    print(f"📝 Assignments saved to {ASSIGNMENTS_FILE}")

def clear_assignments():
    """
    Deletes the assignments file to ensure no stale data persists.
    Call this before the Editor Agent starts a new run.
    """
    if os.path.exists(ASSIGNMENTS_FILE):
        try:
            os.remove(ASSIGNMENTS_FILE)
            print(f"🗑️ Stale assignments cleared: {ASSIGNMENTS_FILE}")
        except Exception as e:
            print(f"⚠️ Could not clear assignments: {e}")

def get_assignment(agent_name: str) -> str:
    """
    Retrieves the specific assignment for an agent.
    Returns an empty string if no assignment is found or file is not from TODAY.
    """
    if not os.path.exists(ASSIGNMENTS_FILE):
        return ""
    
    try:
        with open(ASSIGNMENTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Check if assignment is fresh (from today)
        today_str = datetime.now().strftime("%Y-%m-%d")
        file_date = data.get("date", "")
        
        # If the assignment is not from today, ignore it!
        # This ensures agents don't work on stale instructions.
        if file_date != today_str:
            print(f"⚠️ Assignment found but stale (Date: {file_date}, Today: {today_str}). Ignoring.")
            return ""
        
        data_point = data.get(agent_name, "")
        
        # Handle new structure (dict with instruction/headline) or old structure (string)
        instruction = ""
        if isinstance(data_point, dict):
            instruction = data_point.get("instruction", "")
        elif isinstance(data_point, str):
            instruction = data_point
            
        if instruction:
            return f"\n\n🚨 EDITOR-IN-CHIEF'S INSTRUCTION FOR TODAY ({file_date}):\n{instruction}\nPrioritize this instruction in your research."
        return ""
    except Exception as e:
        print(f"❌ Error reading assignments: {e}")
        return ""
