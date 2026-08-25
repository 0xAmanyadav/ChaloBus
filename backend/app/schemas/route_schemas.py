from pydantic import BaseModel
from typing import List, Optional

# Stop Schema
class StopCreate(BaseModel):
    name: str
    latitude: float
    longitude: float

class StopResponse(StopCreate):
    id: str
    class Config:
        from_attributes = True

# Route Schema
class RouteCreate(BaseModel):
    name: str
    source: str
    destination: str
    organization_id: str
    stop_ids: List[str]  # Is route par aane wale stops ki ID list

class RouteResponse(BaseModel):
    id: str
    name: str
    source: str
    destination: str
    organization_id: str
    stops: List[StopResponse]

    class Config:
        from_attributes = True