"""
Agents Router

Handles agent trigger endpoints.
Imports agent run functions from main module.
ALL ENDPOINTS REQUIRE ADMIN AUTHENTICATION.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
import threading

# Import authentication dependencies
try:
    from auth import get_current_admin, get_current_premium_or_admin
except ImportError:
    # Fallback for testing - always deny in this case
    async def get_current_admin():
        raise HTTPException(status_code=401, detail="Auth module not available")
    async def get_current_premium_or_admin():
        raise HTTPException(status_code=401, detail="Auth module not available")

router = APIRouter()


# Import agent run functions from main
# These will be imported when main.py includes this router
_run_scout_agent = None
_run_medical_ai_agent = None
_run_chemistry_agent = None
_run_science_agent = None
_run_coding_agent = None
_run_arxiv_agent = None
_run_china_ai_agent = None
_run_north_america_research_agent = None
_run_social_science_agent = None
_run_event_assistant = None
_run_explainer_agent = None
_run_editor_assignment = None
_run_editorial_agent = None
_run_editorial_synthesizer = None


def set_agent_functions(**kwargs):
    """
    Set agent run function references.
    Called from main.py after defining run functions.
    """
    global _run_scout_agent, _run_medical_ai_agent, _run_chemistry_agent
    global _run_science_agent, _run_coding_agent, _run_arxiv_agent
    global _run_china_ai_agent, _run_north_america_research_agent
    global _run_social_science_agent, _run_event_assistant
    global _run_explainer_agent, _run_editor_assignment
    global _run_editorial_agent, _run_editorial_synthesizer
    
    _run_scout_agent = kwargs.get('run_scout_agent')
    _run_medical_ai_agent = kwargs.get('run_medical_ai_agent')
    _run_chemistry_agent = kwargs.get('run_chemistry_agent')
    _run_science_agent = kwargs.get('run_science_agent')
    _run_coding_agent = kwargs.get('run_coding_agent')
    _run_arxiv_agent = kwargs.get('run_arxiv_agent')
    _run_china_ai_agent = kwargs.get('run_china_ai_agent')
    _run_north_america_research_agent = kwargs.get('run_north_america_research_agent')
    _run_social_science_agent = kwargs.get('run_social_science_agent')
    _run_event_assistant = kwargs.get('run_event_assistant')
    _run_explainer_agent = kwargs.get('run_explainer_agent')
    _run_editor_assignment = kwargs.get('run_editor_assignment')
    _run_editorial_agent = kwargs.get('run_editorial_agent')
    _run_editorial_synthesizer = kwargs.get('run_editorial_synthesizer')


@router.post("/run-scout", tags=["Agents"])
async def trigger_scout_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Scout/News agent (ADMIN ONLY)"""
    if _run_scout_agent:
        threading.Thread(target=_run_scout_agent, args=("AI News", "general")).start()
        return {"status": "triggered", "agent": "Scout"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/trigger/medical-ai", tags=["Agents"])
@router.post("/run-medical-ai", tags=["Agents"])
async def trigger_medical_ai(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Medical AI agent (ADMIN ONLY)"""
    if _run_medical_ai_agent:
        threading.Thread(target=_run_medical_ai_agent).start()
        return {"status": "triggered", "agent": "Medical AI"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-chemistry", tags=["Agents"])
async def trigger_chemistry_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Chemistry agent (ADMIN ONLY)"""
    if _run_chemistry_agent:
        threading.Thread(target=_run_chemistry_agent).start()
        return {"status": "triggered", "agent": "Chemistry"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-science", tags=["Agents"])
async def trigger_science_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Science agent (ADMIN ONLY)"""
    if _run_science_agent:
        threading.Thread(target=_run_science_agent).start()
        return {"status": "triggered", "agent": "Science"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-coding", tags=["Agents"])
async def trigger_coding_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Coding agent (ADMIN ONLY)"""
    if _run_coding_agent:
        threading.Thread(target=_run_coding_agent).start()
        return {"status": "triggered", "agent": "Coding"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-arxiv", tags=["Agents"])
async def trigger_arxiv_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the arXiv agent (ADMIN ONLY)"""
    if _run_arxiv_agent:
        threading.Thread(target=_run_arxiv_agent).start()
        return {"status": "triggered", "agent": "arXiv"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-china-ai", tags=["Agents"])
async def trigger_china_ai_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the China AI agent (ADMIN ONLY)"""
    if _run_china_ai_agent:
        threading.Thread(target=_run_china_ai_agent).start()
        return {"status": "triggered", "agent": "China AI"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-north-america", tags=["Agents"])
async def trigger_north_america_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the North America Research agent (ADMIN ONLY)"""
    if _run_north_america_research_agent:
        threading.Thread(target=_run_north_america_research_agent).start()
        return {"status": "triggered", "agent": "North America Research"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-social-science", tags=["Agents"])
async def trigger_social_science_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Social Science agent (ADMIN ONLY)"""
    if _run_social_science_agent:
        threading.Thread(target=_run_social_science_agent).start()
        return {"status": "triggered", "agent": "Social Science"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-event-assistant", tags=["Agents"])
async def trigger_event_assistant_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Event Assistant agent (ADMIN ONLY)"""
    if _run_event_assistant:
        threading.Thread(target=_run_event_assistant).start()
        return {"status": "triggered", "agent": "Event Assistant"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-explainer", tags=["Agents"])
async def trigger_explainer_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Explainer agent (ADMIN ONLY)"""
    if _run_explainer_agent:
        threading.Thread(target=_run_explainer_agent).start()
        return {"status": "triggered", "agent": "Explainer"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-editor-assignment", tags=["Agents"])
async def trigger_editor_assignment_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Editor Assignment agent (ADMIN ONLY)"""
    if _run_editor_assignment:
        threading.Thread(target=_run_editor_assignment).start()
        return {"status": "triggered", "agent": "Editor Assignment"}
    return {"status": "error", "message": "Agent function not initialized"}


@router.post("/run-editorial", tags=["Agents"])
async def trigger_editorial_agent(admin: dict = Depends(get_current_admin)):
    """Manually trigger the Editorial agent (ADMIN ONLY)"""
    if _run_editorial_agent:
        threading.Thread(target=_run_editorial_agent).start()
        return {"status": "triggered", "agent": "Editorial"}
    return {"status": "error", "message": "Agent function not initialized"}


class GrandmasterRequest(BaseModel):
    topic: Optional[str] = None
    goal: Optional[str] = None

@router.post("/run-editorial-synthesizer", tags=["Agents"])
async def trigger_editorial_synthesizer(
    request: GrandmasterRequest = None, 
    user: dict = Depends(get_current_premium_or_admin)
):
    """
    Manually trigger the Editorial Synthesizer (Grandmaster) agent.
    
    Access: Admin users OR paid subscribers (Custom/Premium tier)
    
    This is the only agent trigger endpoint available to paid subscribers.
    Other agent endpoints require full admin access.
    """
    if _run_editorial_synthesizer:
        topic = request.topic if request else None
        goal = request.goal if request else None
        
        # Log who triggered it
        access_reason = user.get("access_reason", "unknown")
        username = user.get("username", "unknown")
        print(f"🎯 Grandmaster triggered by {username} ({access_reason})")
        
        threading.Thread(target=_run_editorial_synthesizer, kwargs={"topic": topic, "goal": goal}).start()
        return {
            "status": "triggered", 
            "agent": "Editorial Synthesizer (Grandmaster)", 
            "topic": topic, 
            "triggered_by": username,
            "access_type": access_reason,
            "note": "This will take 25-40 minutes to complete"
        }
    return {"status": "error", "message": "Agent function not initialized"}


@router.get("/api/agents/status", tags=["Agents"])
async def get_agent_status():
    """Get status of all agents"""
    try:
        from agent_monitor import agent_monitor
        statuses = agent_monitor.get_all_statuses()
        return {"statuses": statuses}
    except Exception as e:
        return {"error": str(e)}
