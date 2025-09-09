from typing import List

from pydantic import BaseModel

from .activity import ActivityOut
from .building import BuildingOut
from .phone import PhoneOut


class OrganizationListItem(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class OrganizationDetail(BaseModel):
    id: int
    name: str
    building: BuildingOut
    phones: List[PhoneOut]
    activities: List[ActivityOut]

    model_config = {"from_attributes": True}
