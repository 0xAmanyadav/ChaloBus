import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.models import Organization, User, Depot, Fleet, Driver, RoleEnum, Bus
from app.core.dependencies import get_current_user
from app.core.security import get_password_hash
from app.schemas.org_schemas import OrgAndAdminCreate, FleetDepotCreate, DriverRegister, BusCreate

router = APIRouter(prefix="/hierarchy", tags=["Hierarchical & Operations Management"])

# --- Security Dependency Helpers ---
def require_super_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != RoleEnum.SUPER_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access restricted to Super Admin only."
        )
    return current_user

def require_org_admin(current_user: User = Depends(get_current_user)):
    if current_user.role not in [RoleEnum.SUPER_ADMIN, RoleEnum.ORGANIZATION_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access restricted to Organization Admin."
        )
    return current_user


# --- 1. SUPER ADMIN: Register Organization & Org Admin Simultaneously ---
@router.post("/organizations-with-admin", status_code=status.HTTP_201_CREATED)
def register_organization_and_admin(
    data: OrgAndAdminCreate, 
    db: Session = Depends(get_db), 
    admin: User = Depends(require_super_admin)
):
    # Check if organization code already exists
    if db.query(Organization).filter(Organization.code == data.org_code).first():
        raise HTTPException(status_code=400, detail="Organization code already exists.")
        
    # Check if admin email is already registered
    if db.query(User).filter(User.email == data.admin_email).first():
        raise HTTPException(status_code=400, detail="Admin email already registered.")
        
    # Step A: Create Organization record
    new_org = Organization(
        id=str(uuid.uuid4()),
        name=data.org_name,
        code=data.org_code,
        is_verified=True
    )
    db.add(new_org)
    db.commit()
    
    # Step B: Hash password and create Organization Admin user linked to this Org
    hashed_pwd = get_password_hash(data.admin_password)
    new_admin = User(
        id=str(uuid.uuid4()),
        email=data.admin_email,
        password_hash=hashed_pwd,
        full_name=data.admin_full_name,
        phone=data.admin_phone,
        role=RoleEnum.ORGANIZATION_ADMIN,
        organization_id=new_org.id
    )
    db.add(new_admin)
    db.commit()
    
    return {
        "message": "Organization and Organization Admin created successfully",
        "organization_id": new_org.id,
        "admin_email": new_admin.email
    }


# --- 2. ORG ADMIN: Create Depot or Fleet inside their Organization ---
@router.post("/depot-or-fleet", status_code=status.HTTP_201_CREATED)
def create_depot_or_fleet(
    data: FleetDepotCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_org_admin)
):
    # Automatically bind to the logged-in admin's organization
    org_id = current_user.organization_id
    if not org_id:
        raise HTTPException(status_code=400, detail="User is not linked to any organization.")
        
    if data.is_depot:
        if not data.city:
            raise HTTPException(status_code=400, detail="City is required for Depots.")
        new_depot = Depot(
            id=str(uuid.uuid4()),
            name=data.name,
            city=data.city,
            organization_id=org_id
        )
        db.add(new_depot)
        db.commit()
        db.refresh(new_depot)
        return {"message": "Depot created successfully", "depot_id": new_depot.id}
    else:
        new_fleet = Fleet(
            id=str(uuid.uuid4()),
            name=data.name,
            organization_id=org_id
        )
        db.add(new_fleet)
        db.commit()
        db.refresh(new_fleet)
        return {"message": "Fleet created successfully", "fleet_id": new_fleet.id}


# --- 3. ORG ADMIN: Register Driver & Link to Bus ---
@router.post("/drivers", status_code=status.HTTP_201_CREATED)
def register_driver(
    data: DriverRegister, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_org_admin)
):
    org_id = current_user.organization_id
    if not org_id:
        raise HTTPException(status_code=400, detail="User is not linked to any organization.")

    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Driver email already exists.")

    hashed_pwd = get_password_hash(data.password)

    # Step A: Create user account with DRIVER role
    driver_user = User(
        id=str(uuid.uuid4()),
        email=data.email,
        password_hash=hashed_pwd,
        full_name=data.full_name,
        phone=data.phone,
        role=RoleEnum.DRIVER,
        organization_id=org_id
    )
    db.add(driver_user)
    db.commit()
    
    # Step B: Create Driver profile linked to user, org, and optional bus
    new_driver = Driver(
        id=str(uuid.uuid4()),
        user_id=driver_user.id,
        license_number=data.license_number,
        organization_id=org_id,
        assigned_bus_id=data.bus_id
    )
    db.add(new_driver)
    db.commit()
    
    return {"message": "Driver registered and linked successfully", "driver_id": new_driver.id}


# --- 4. ORG ADMIN: Register Bus (Consolidated from fleet_depot.py) ---
@router.post("/buses", status_code=status.HTTP_201_CREATED)
def register_bus(
    data: BusCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_org_admin)
):
    org_id = current_user.organization_id
    if not org_id:
        raise HTTPException(status_code=400, detail="Admin is not linked to any organization.")

    existing = db.query(Bus).filter(Bus.registration_no == data.registration_no).first()
    if existing:
        raise HTTPException(status_code=400, detail="Bus with this registration number already exists.")
    
    new_bus = Bus(
        id=str(uuid.uuid4()),
        registration_no=data.registration_no,
        capacity=data.capacity,
        model=data.model,
        bus_type=data.bus_type,
        organization_id=org_id,
        depot_id=data.depot_id,
        fleet_id=data.fleet_id
    )
    db.add(new_bus)
    db.commit()
    db.refresh(new_bus)
    return {"message": "Bus registered successfully", "bus_id": new_bus.id, "registration_no": new_bus.registration_no}