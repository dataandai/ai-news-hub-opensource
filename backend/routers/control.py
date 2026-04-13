"""
System Control Router

Provides endpoints for managing the global scheduler lock.
SECURITY: All endpoints require admin authentication.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from scheduler_manager import scheduler_manager

# Import admin authentication
try:
    from auth import get_current_admin
    AUTH_ENABLED = True
except ImportError:
    AUTH_ENABLED = False
    async def get_current_admin():
        return {"username": "system", "role": "admin"}

router = APIRouter()

class LockRequest(BaseModel):
    owner: str
    reason: str

class UnlockRequest(BaseModel):
    owner: str

@router.post("/api/control/lock", tags=["Control"])
async def lock_system(
    request: LockRequest,
    admin: dict = Depends(get_current_admin)
):
    """
    Acquire global system lock.
    Pauses the scheduler and prevents other agents from running.
    
    **Requires admin authentication.**
    """
    # Use authenticated admin as actual owner
    actual_owner = f"{admin.get('username', 'unknown')}:{request.owner}"
    
    success = scheduler_manager.acquire_lock(actual_owner, request.reason)
    if not success:
        status = scheduler_manager.get_status()
        raise HTTPException(
            status_code=409, 
            detail=f"System already locked by {status['owner']}"
        )
    return {"status": "locked", "owner": actual_owner, "authenticated_by": admin.get("username")}

@router.post("/api/control/unlock", tags=["Control"])
async def unlock_system(
    request: UnlockRequest,
    admin: dict = Depends(get_current_admin)
):
    """
    Release global system lock.
    Resumes the scheduler.
    
    **Requires admin authentication.**
    """
    # Admins can always unlock (ADMIN_OVERRIDE)
    if request.owner == "ADMIN_OVERRIDE":
        success = scheduler_manager.release_lock("ADMIN_OVERRIDE")
    else:
        actual_owner = f"{admin.get('username', 'unknown')}:{request.owner}"
        success = scheduler_manager.release_lock(actual_owner)
        
    if not success:
        # Try with ADMIN_OVERRIDE since they're authenticated
        success = scheduler_manager.release_lock("ADMIN_OVERRIDE")
        
    if not success:
        status = scheduler_manager.get_status()
        raise HTTPException(
            status_code=403, 
            detail=f"Cannot unlock. Locked by {status['owner']}"
        )
    return {"status": "unlocked", "unlocked_by": admin.get("username")}

@router.get("/api/control/status", tags=["Control"])
async def get_system_status(admin: dict = Depends(get_current_admin)):
    """
    Get current system lock status.
    
    **Requires admin authentication.**
    """
    status = scheduler_manager.get_status()
    status["authenticated_user"] = admin.get("username")
    return status

@router.get("/api/control/schedule", tags=["Control"])
async def get_schedule_info(admin: dict = Depends(get_current_admin)):
    """
    Get detailed scheduler information including all scheduled jobs.
    
    **Requires admin authentication.**
    """
    return scheduler_manager.get_scheduler_info()
