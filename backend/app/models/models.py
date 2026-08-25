import enum
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

# ==========================================
# 1. ENUMS (Fixed options for Roles & Status)
# ==========================================

class RoleEnum(str, enum.Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ORGANIZATION_ADMIN = "ORGANIZATION_ADMIN"
    FLEET_MANAGER = "FLEET_MANAGER"
    DRIVER = "DRIVER"
    PASSENGER = "PASSENGER"

class TripStatusEnum(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"

# ==========================================
# 2. CORE DATABASE TABLES
# ==========================================

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, unique=True, index=True, nullable=False) # e.g., UPSRTC, CHALO_PVT
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    users = relationship("User", back_populates="organization")
    depots = relationship("Depot", back_populates="organization")
    fleets = relationship("Fleet", back_populates="organization", cascade="all, delete-orphan")
    buses = relationship("Bus", back_populates="organization")
    routes = relationship("Route", back_populates="organization")
    drivers = relationship("Driver", back_populates="organization")


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.PASSENGER)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    organization = relationship("Organization", back_populates="users")
    driver_profile = relationship("Driver", back_populates="user", uselist=False)
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")


class Depot(Base):
    __tablename__ = "depots"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    city = Column(String, nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)

    organization = relationship("Organization", back_populates="depots")
    buses = relationship("Bus", back_populates="depot")


class Fleet(Base):
    __tablename__ = "fleets"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)

    organization = relationship("Organization", back_populates="fleets")
    buses = relationship("Bus", back_populates="fleet")


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    license_number = Column(String, unique=True, nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    assigned_bus_id = Column(String, ForeignKey("buses.id"), unique=True, nullable=True)

    user = relationship("User", back_populates="driver_profile")
    organization = relationship("Organization", back_populates="drivers")
    bus = relationship("Bus", back_populates="driver", uselist=False)
    trips = relationship("Trip", back_populates="driver")


class Bus(Base):
    __tablename__ = "buses"

    id = Column(String, primary_key=True, index=True)
    registration_no = Column(String, unique=True, index=True, nullable=False)
    capacity = Column(Integer, nullable=False)
    model = Column(String, nullable=True)
    bus_type = Column(String, default="NON-AC")
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)
    depot_id = Column(String, ForeignKey("depots.id"), nullable=True)
    fleet_id = Column(String, ForeignKey("fleets.id"), nullable=True)

    organization = relationship("Organization", back_populates="buses")
    depot = relationship("Depot", back_populates="buses")
    fleet = relationship("Fleet", back_populates="buses")
    driver = relationship("Driver", back_populates="bus")
    trips = relationship("Trip", back_populates="bus")


class Route(Base):
    __tablename__ = "routes"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    source = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=False)

    organization = relationship("Organization", back_populates="routes")
    route_stops = relationship("RouteStop", back_populates="route", cascade="all, delete-orphan")
    trips = relationship("Trip", back_populates="route")


class Stop(Base):
    __tablename__ = "stops"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    route_stops = relationship("RouteStop", back_populates="stop", cascade="all, delete-orphan")


class RouteStop(Base):
    __tablename__ = "route_stops"

    id = Column(String, primary_key=True, index=True)
    route_id = Column(String, ForeignKey("routes.id"), nullable=False)
    stop_id = Column(String, ForeignKey("stops.id"), nullable=False)
    stop_order = Column(Integer, nullable=False)

    route = relationship("Route", back_populates="route_stops")
    stop = relationship("Stop", back_populates="route_stops")


class Trip(Base):
    __tablename__ = "trips"

    id = Column(String, primary_key=True, index=True)
    bus_id = Column(String, ForeignKey("buses.id"), nullable=False)
    route_id = Column(String, ForeignKey("routes.id"), nullable=False)
    driver_id = Column(String, ForeignKey("drivers.id"), nullable=False)
    status = Column(Enum(TripStatusEnum), default=TripStatusEnum.SCHEDULED)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)

    bus = relationship("Bus", back_populates="trips")
    route = relationship("Route", back_populates="trips")
    driver = relationship("Driver", back_populates="trips")
    gps_locations = relationship("GpsLocation", back_populates="trip", cascade="all, delete-orphan")


class GpsLocation(Base):
    __tablename__ = "gps_locations"

    id = Column(String, primary_key=True, index=True)
    trip_id = Column(String, ForeignKey("trips.id", ondelete="CASCADE"), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    speed = Column(Float, default=0.0)
    heading = Column(Float, default=0.0)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    trip = relationship("Trip", back_populates="gps_locations")


class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    route_id = Column(String, nullable=True)
    bus_id = Column(String, nullable=True)

    user = relationship("User", back_populates="favorites")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="audit_logs")