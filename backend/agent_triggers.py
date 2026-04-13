"""
Manual Agent Trigger Endpoints for Admin Panel
"""

from fastapi import BackgroundTasks

@app.post("/run-scout")
async def trigger_scout(background_tasks: BackgroundTasks):
    """Manual trigger for News Scout agent"""
    background_tasks.add_task(run_news_agent)
    return {"status": "dispatched", "agent": "News Scout"}

@app.post("/run-business")
async def trigger_business(background_tasks: BackgroundTasks):
    """Manual trigger for Business agent"""
    background_tasks.add_task(run_business_agent)
    return {"status": "dispatched", "agent": "Business"}

@app.post("/run-science")
async def trigger_science(background_tasks: BackgroundTasks):
    """Manual trigger for Science agent"""
    background_tasks.add_task(run_science_agent)
    return {"status": "dispatched", "agent": "Science"}

@app.post("/run-coding")
async def trigger_coding(background_tasks: BackgroundTasks):
    """Manual trigger for Coding agent"""
    background_tasks.add_task(run_coding_agent)
    return {"status": "dispatched", "agent": "Coding"}

@app.post("/run-china-ai")
async def trigger_china_ai(background_tasks: BackgroundTasks):
    """Manual trigger for China AI agent"""
    background_tasks.add_task(run_china_ai_agent)
    return {"status": "dispatched", "agent": "China AI"}

@app.post("/run-insight")
async def trigger_insight(background_tasks: BackgroundTasks):
    """Manual trigger for Insight agent"""
    background_tasks.add_task(run_insight_agent)
    return {"status": "dispatched", "agent": "Insight"}

@app.post("/run-arxiv")
async def trigger_arxiv(background_tasks: BackgroundTasks):
    """Manual trigger for arXiv agent"""
    background_tasks.add_task(run_arxiv_agent)
    return {"status": "dispatched", "agent": "arXiv"}

@app.post("/run-north-america")
async def trigger_north_america(background_tasks: BackgroundTasks):
    """Manual trigger for North America agent"""
    background_tasks.add_task(run_north_america_research_agent)
    return {"status": "dispatched", "agent": "North America"}

@app.post("/run-event-assistant")
async def trigger_event_assistant(background_tasks: Back groundTasks):
    """Manual trigger for Event Assistant agent"""
    background_tasks.add_task(run_event_assistant)
    return {"status": "dispatched", "agent": "Event Assistant"}

@app.post("/run-explainer")
async def trigger_explainer(background_tasks: BackgroundTasks):
    """Manual trigger for Explainer agent"""
    background_tasks.add_task(run_explainer_agent)
    return {"status": "dispatched", "agent": "Explainer"}

@app.post("/run-editor-assignment")
async def trigger_editor(background_tasks: BackgroundTasks):
    """Manual trigger for Editor agent"""
    background_tasks.add_task(run_editor_agent)
    return {"status": "dispatched", "agent": "Editor"}

@app.post("/run-editorial")
async def trigger_editorial(background_tasks: BackgroundTasks):
    """Manual trigger for Editorial agent"""
    background_tasks.add_task(run_editorial_agent)
    return {"status": "dispatched", "agent": "Editorial"}

@app.post("/trigger/medical-ai")
async def trigger_medical_ai(background_tasks: BackgroundTasks):
    """Manual trigger for Medical AI agent"""
    background_tasks.add_task(run_medical_ai_agent)
    return {"status": "dispatched", "agent": "Medical AI"}
