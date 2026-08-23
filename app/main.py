import time
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .exceptions import (
    DeviceNotFound,
    DomosError,
    DuplicateDevice,
    InvalidDeviceState,
)
from .models import Device, DeviceCreate, DeviceLog, DeviceType, StateUpdate
from .store import DeviceStore

app = FastAPI(
    title="Domos - Smart Home IoT Manager",
    version="1.0.0",
    description="FastAPI Smart Home IoT Manager with middleware, custom headers, Enum validation and state-change logs.",
)

store = DeviceStore()

VALID_STATES = {
    DeviceType.light: {"on", "off"},
    DeviceType.fan: {"on", "off"},
    DeviceType.camera: {"on", "off"},
    DeviceType.lock: {"locked", "unlocked"},
}

def validate_state(device_type: DeviceType, state: str):
    if device_type == DeviceType.thermostat:
        try:
            value = float(state)
        except ValueError:
            raise InvalidDeviceState(
                "Thermostat state must be a numeric temperature value."
            )
        if not -50 <= value <= 100:
            raise InvalidDeviceState(
                "Thermostat temperature must be between -50 and 100."
            )
        return

    if state.lower() not in VALID_STATES[device_type]:
        allowed = ", ".join(sorted(VALID_STATES[device_type]))
        raise InvalidDeviceState(
            f"Invalid state '{state}' for {device_type.value}. Allowed states: {allowed}."
        )

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000

    print(
        f"{request.method} {request.url.path} "
        f"completed in {elapsed_ms:.2f} ms"
    )
    response.headers["X-Process-Time"] = f"{elapsed_ms:.2f} ms"
    return response

@app.exception_handler(DomosError)
async def domos_error_handler(request: Request, exc: DomosError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.code, "detail": exc.detail},
    )

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        item = dict(error)
        if "ctx" in item:
            item["ctx"] = {k: str(v) for k, v in item["ctx"].items()}
        errors.append(item)
    return JSONResponse(
        status_code=422,
        content={"error": "validation_error", "detail": errors},
    )

@app.post("/devices", response_model=Device, status_code=201, tags=["Devices"])
def register_device(data: DeviceCreate):
    if data.id in store.devices:
        raise DuplicateDevice(f"Device ID {data.id} already exists.")

    validate_state(data.type, data.state)

    device = Device(**data.model_dump())
    store.add_device(device)
    return device

@app.get("/devices", response_model=list[Device], tags=["Devices"])
def list_devices(room: str | None = None):
    devices = list(store.devices.values())
    if room is not None:
        room_lower = room.strip().casefold()
        devices = [
            device for device in devices
            if device.room.casefold() == room_lower
        ]
    return devices

@app.patch(
    "/devices/{device_id}/state",
    response_model=Device,
    tags=["Devices"],
)
def update_device_state(device_id: int, data: StateUpdate):
    device = store.devices.get(device_id)
    if not device:
        raise DeviceNotFound(f"Device ID {device_id} not found.")

    validate_state(device.type, data.state)

    if device.state != data.state:
        old_state = device.state
        device.state = data.state
        store.add_log(device.id, old_state, data.state)

    return device

@app.get(
    "/devices/{device_id}/logs",
    response_model=list[DeviceLog],
    tags=["Logs"],
)
def get_device_logs(device_id: int):
    if device_id not in store.devices:
        raise DeviceNotFound(f"Device ID {device_id} not found.")
    return store.logs.get(device_id, [])[:10]

@app.delete("/devices/{device_id}", status_code=204, tags=["Devices"])
def delete_device(device_id: int):
    if device_id not in store.devices:
        raise DeviceNotFound(f"Device ID {device_id} not found.")
    store.delete_device(device_id)
    return None
