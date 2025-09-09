from pydantic import BaseModel


class PhoneOut(BaseModel):
    id: int
    phone: str

    model_config = {"from_attributes": True}
