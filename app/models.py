from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table
from sqlalchemy.orm import relationship

from app.database import Base

# ----------------------------------------------------------------
# Association table: Organization <-> Activity (M2M)
# ----------------------------------------------------------------
organization_activity = Table(
    "organization_activity",
    Base.metadata,
    Column(
        "organization_id",
        Integer,
        ForeignKey("organizations.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "activity_id",
        Integer,
        ForeignKey("activities.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


# ----------------------------------------------------------------
# Building
# ----------------------------------------------------------------
class Building(Base):
    __tablename__ = "buildings"

    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(500), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    organizations = relationship("Organization", back_populates="building")


# ----------------------------------------------------------------
# Activity (self-referential tree)
# ----------------------------------------------------------------
class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    parent_id = Column(
        Integer, ForeignKey("activities.id", ondelete="SET NULL"), nullable=True
    )

    parent = relationship(
        "Activity", remote_side="Activity.id", back_populates="children"
    )
    children = relationship("Activity", back_populates="parent")

    organizations = relationship(
        "Organization", secondary=organization_activity, back_populates="activities"
    )


# ----------------------------------------------------------------
# Phone (O2M with Organization)
# ----------------------------------------------------------------
class Phone(Base):
    __tablename__ = "phones"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(50), nullable=False)
    organization_id = Column(
        Integer, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )

    organization = relationship("Organization", back_populates="phones")


# ----------------------------------------------------------------
# Organization
# ----------------------------------------------------------------
class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(300), nullable=False, index=True)
    building_id = Column(
        Integer, ForeignKey("buildings.id", ondelete="SET NULL"), nullable=True
    )

    building = relationship("Building", back_populates="organizations")
    phones = relationship(
        "Phone", back_populates="organization", cascade="all, delete-orphan"
    )
    activities = relationship(
        "Activity", secondary=organization_activity, back_populates="organizations"
    )
