from enum import Enum
from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator

class DeviceType(str, Enum):
    light = "light"
    thermostat = "thermostat"
    fan = "fan"
    camera = "camera"
    lock = "lock"

class Device(BaseModel):
    id: int
    name: str = Field(..., min_length=1)
    type: DeviceType
    room: str = Field(..., min_length=1)
    state: str = Field(..., min_length=1)

    @field_validator("name", "room", "state")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be blank.")
        return value.strip()

class DeviceCreate(BaseModel):
    id: int
    name: str = Field(..., min_length=1)
    type: DeviceType
    room: str = Field(..., min_length=1)
    state: str = Field(..., min_length=1)

    @field_validator("name", "room", "state")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be blank.")
        return value.strip()

class StateUpdate(BaseModel):
    state: str = Field(..., min_length=1)

    @field_validator("state")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("State must not be blank.")
        return value.strip()

class DeviceLog(BaseModel):
    id: int
    device_id: int
    old_state: str
    new_state: str
    timestamp: datetime

class ErrorResponse(BaseModel):
    error: str
    detail: str

def utc_now() -> datetime:
    return datetime.now(timezone.utc)
