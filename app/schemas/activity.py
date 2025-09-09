from pydantic import BaseModel


class ActivityOut(BaseModel):
    id: int
    name: str
    parent_id: int | None = None
    level: int

    model_config = {"from_attributes": True}
