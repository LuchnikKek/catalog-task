from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, ConfigDict


# ----------------------------------------------------------------
# Building
# ----------------------------------------------------------------
class BuildingBase(BaseModel):
    address: str
    latitude: float
    longitude: float


class BuildingCreate(BuildingBase):
    pass


class BuildingOut(BuildingBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------------
# Activity
# ----------------------------------------------------------------
class ActivityBase(BaseModel):
    name: str
    parent_id: Optional[int] = None


class ActivityCreate(ActivityBase):
    pass


class ActivityOut(ActivityBase):
    id: int
    children: list[ActivityOut] = []
    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------------
# Phone
# ----------------------------------------------------------------
class PhoneOut(BaseModel):
    id: int
    number: str
    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------------
# Organization
# ----------------------------------------------------------------
class OrganizationBase(BaseModel):
    name: str
    building_id: Optional[int] = None


class OrganizationCreate(OrganizationBase):
    phones: list[str] = []
    activity_ids: list[int] = []


class OrganizationOut(OrganizationBase):
    id: int
    building: Optional[BuildingOut] = None
    phones: list[PhoneOut] = []
    activities: list[ActivityOut] = []
    model_config = ConfigDict(from_attributes=True)
