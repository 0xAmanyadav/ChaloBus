from pydantic import BaseModel, EmailStr
from typing import Optional

# Hierarchy & Org Admin Creation Schemas
class OrgAndAdminCreate(BaseModel):
    org_name: str
    org_code: str
    admin_email: EmailStr
    admin_password: str
    admin_full_name: str
    admin_phone: str

class FleetDepotCreate(BaseModel):
    name: str
    city: Optional[str] = None
    is_depot: bool = True  # True = Depot (Govt), False = Fleet (Private)

class DriverRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: str
    license_number: str
    bus_id: Optional[str] = None

# Bus Registration Schema
class BusCreate(BaseModel):
    registration_no: str
    capacity: int
    model: Optional[str] = None
    bus_type: str = "NON-AC"
    depot_id: Optional[str] = None
    fleet_id: Optional[str] = None