from pydantic import BaseModel, EmailStr, Field
from typing import List

class UserIn(BaseModel):
    name: str = Field(..., example="Иванов Иван Иванович")
    email: EmailStr = Field(..., example="ivanov@mail.ru")
    phone: str = Field(..., example="+7 900 000 00 00")

class PerevalImageIn(BaseModel):
    img_url: str
    title: str = ""

class PerevalIn(BaseModel):
    latitude: float
    longitude: float
    height: float
    title: str
    user: UserIn
    images: List[PerevalImageIn]

from pydantic import BaseModel
from typing import Literal

class StatusPatch(BaseModel):
    status: Literal["new", "pending", "accepted", "rejected"]
