import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from app.models.models import User
from app.schemas.auth_schemas import UserCreate, UserLogin, TokenResponse
from app.models.models import Driver  # Driver model import karein
from app.schemas.auth_schemas import DriverLogin, TokenRefreshRequest

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    # 1. Check karein ki email pehle se registered toh nahi hai
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered with another account."
        )
    
    # 2. Password ko secure hash me convert karein
    hashed_password = get_password_hash(user_data.password)
    
    # 3. Naya User object banayein (ID ke liye UUID generate karna zaroori hai kyunki id primary key string hai)
    new_user = User(
        id=str(uuid.uuid4()),
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        phone=user_data.phone_number,  # schema ka phone_number model ke 'phone' column me map hoga
        role=user_data.role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "message": "User registered successfully!",
        "user_id": new_user.id,
        "email": new_user.email,
        "role": new_user.role
    }


@router.post("/login", response_model=TokenResponse)
def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
    
    token_data = {"sub": user.email, "role": user.role.value if hasattr(user.role, "value") else user.role}
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }




# 1. DRIVER LOGIN ENDPOINT
@router.post("/driver-login", response_model=TokenResponse)
def driver_login(credentials: DriverLogin, db: Session = Depends(get_db)):
    # 1. Pehle phone number se User ko dhoondhein
    user = db.query(User).filter(User.phone == credentials.phone).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password."
        )
    
    # 2. Password verify karein
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password."
        )
    
    # 3. Check karein ki kya yeh user sach me 'drivers' table me registered hai ya nahi
    driver_profile = db.query(Driver).filter(Driver.user_id == user.id).first()
    if not driver_profile:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access Denied: You are not registered as a driver in any organization."
        )
    
    # 4. Token generate karein (organization_id bhi include kar sakte hain multi-tenancy ke liye)
    token_data = {
        "sub": user.email, 
        "role": "DRIVER",
        "org_id": driver_profile.organization_id
    }
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# 2. REFRESH TOKEN ENDPOINT
@router.post("/refresh", response_model=TokenResponse)
def refresh_access_token(body: TokenRefreshRequest, db: Session = Depends(get_db)):
    from app.core.security import verify_token
    
    # Refresh token verify karein
    payload = verify_token(body.refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token."
        )
    
    email = payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User no longer exists."
        )
    
    # Naya Access Token generate karein
    token_data = {"sub": user.email, "role": user.role.value if hasattr(user.role, "value") else user.role}
    new_access_token = create_access_token(data=token_data)
    
    return {
        "access_token": new_access_token,
        "refresh_token": body.refresh_token,  # Purana refresh token hi return kar sakte hain
        "token_type": "bearer"
    }

# 3. ADMIN LOGIN ENDPOINT
@router.post("/admin-login", response_model=TokenResponse)
def admin_login(credentials: UserLogin, db: Session = Depends(get_db)):
    # 1. Email se User ko dhoondhein
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
    
    # 2. Check karein ki user ka role Admin hai ya nahi
    # Yahan hum SUPER_ADMIN ya ORGANIZATION_ADMIN dono ko allow kar rahe hain
    user_role = user.role.value if hasattr(user.role, "value") else user.role
    if user_role not in ["SUPER_ADMIN"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access Denied: You do not have administrator privileges."
        )
    
    # 3. Token generate karein
    token_data = {
        "sub": user.email, 
        "role": user_role
    }
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }







# 4. ORGANIZATION ADMIN LOGIN ENDPOINT
@router.post("/org-admin-login", response_model=TokenResponse)
def org_admin_login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
    
    user_role = user.role.value if hasattr(user.role, "value") else user.role
    
    # Yahan sirf ORGANIZATION_ADMIN ko allow karenge, Super Admin ko nahi!
    if user_role != "ORGANIZATION_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access Denied: You are not an Organization Administrator."
        )
    
    # Token me organization_id bhi zaroor pass karein taaki pata chale yeh kis org ka admin hai
    token_data = {
        "sub": user.email, 
        "role": user_role,
        "org_id": user.organization_id
    }
    access_token = create_access_token(data=token_data)
    refresh_token = create_refresh_token(data=token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }