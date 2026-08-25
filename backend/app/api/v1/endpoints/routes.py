import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Route, Stop, RouteStop, Organization
from app.schemas.route_schemas import StopCreate, RouteCreate

router = APIRouter(prefix="/routes", tags=["Routes & Stops Management"])

# 1. Create a Bus Stop
@router.post("/stops", status_code=status.HTTP_201_CREATED)
def create_stop(stop_data: StopCreate, db: Session = Depends(get_db)):
    new_stop = Stop(
        id=str(uuid.uuid4()),
        name=stop_data.name,
        latitude=stop_data.latitude,
        longitude=stop_data.longitude
    )
    db.add(new_stop)
    db.commit()
    db.refresh(new_stop)
    return {"message": "Stop created successfully", "stop_id": new_stop.id, "name": new_stop.name}

# 2. Create a Bus Route with Sequential Stops
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_route(route_data: RouteCreate, db: Session = Depends(get_db)):
    # Check if organization exists
    org = db.query(Organization).filter(Organization.id == route_data.organization_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found.")
    
    # Create Route
    new_route = Route(
        id=str(uuid.uuid4()),
        name=route_data.name,
        source=route_data.source,
        destination=route_data.destination,
        organization_id=route_data.organization_id
    )
    db.add(new_route)
    db.commit()
    db.refresh(new_route)

    # Link Stops sequentially via RouteStop junction table
    for index, stop_id in enumerate(route_data.stop_ids):
        stop = db.query(Stop).filter(Stop.id == stop_id).first()
        if not stop:
            continue  # Skip invalid stop IDs or raise error
        
        route_stop = RouteStop(
            id=str(uuid.uuid4()),
            route_id=new_route.id,
            stop_id=stop_id,
            stop_order=index + 1
        )
        db.add(route_stop)
    
    db.commit()
    return {"message": "Route created successfully with stops", "route_id": new_route.id}