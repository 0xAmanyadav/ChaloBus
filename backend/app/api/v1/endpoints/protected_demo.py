from fastapi import APIRouter, Depends
from app.models.models import User
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/api/v1", tags=["Protected Testing"])

# 1. Passenger Only Endpoint
@router.get("/passenger/dashboard")
def passenger_dashboard(current_user: User = Depends(require_role(["PASSENGER"]))):
    return {
        "message": f"Welcome Passenger {current_user.full_name}!",
        "info": "Ye passenger dashboard hai, yahan sirf passengers aa sakte hain."
    }

# 2. Driver Only Endpoint (Jispar abhi humne kaam kiya)
@router.get("/driver/trips")
def driver_trips(current_user: User = Depends(require_role(["DRIVER"]))):
    return {
        "message": f"Welcome Driver {current_user.full_name}!",
        "info": "Ye driver trip management panel hai."
    }

# 3. Admin Only Endpoint
@router.get("/admin/analytics")
def admin_analytics(current_user: User = Depends(require_role(["SUPER_ADMIN", "ORGANIZATION_ADMIN"]))):
    return {
        "message": f"Welcome Admin {current_user.full_name}!",
        "info": "Ye organization management aur system analytics data hai."
    }