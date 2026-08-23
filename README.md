# Domos — FastAPI Smart Home IoT Manager

Domos is a FastAPI Smart Home IoT Manager demonstrating:

- Device type Enum validation
- Custom response headers
- HTTP middleware
- Request execution-time logging
- Device state management
- Case-insensitive room filtering
- State-change logs
- Latest 10 logs per device
- Device ID uniqueness
- Bonus state validation by device type
- Global application error handling

## Project structure

```text
Domos/
├── app/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── main.py
│   ├── models.py
│   └── store.py
├── tests/
│   ├── __init__.py
│   └── test_api.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Setup

Python 3.12+ is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

Swagger:

```text
http://127.0.0.1:8000/docs
```

## API

### Register device

```http
POST /devices
```

Example:

```json
{
  "id": 101,
  "name": "Living Light",
  "type": "light",
  "room": "Living Room",
  "state": "off"
}
```

Returns `201 Created`.

Device IDs must be unique.

### List devices

```http
GET /devices
```

Filter by room:

```text
GET /devices?room=Living%20Room
```

The room comparison is case-insensitive, so `living room`, `Living Room`, and `LIVING ROOM` match the same room.

### Update device state

```http
PATCH /devices/{device_id}/state
```

Example:

```json
{
  "state": "on"
}
```

When the state actually changes, a log is created.

If the new state is the same as the old state, no duplicate state-change log is created.

### Get logs

```http
GET /devices/{device_id}/logs
```

Returns the newest state changes first and never more than 10 logs.

### Delete device

```http
DELETE /devices/{device_id}
```

Returns `204 No Content`.

## Device types

The `DeviceType` Enum contains exactly:

```text
light
thermostat
fan
camera
lock
```

## Bonus state validation

The implementation also validates states based on device type:

| Device | Allowed state |
|---|---|
| Light | `on`, `off` |
| Fan | `on`, `off` |
| Camera | `on`, `off` |
| Lock | `locked`, `unlocked` |
| Thermostat | numeric temperature |

Thermostat values are additionally restricted to `-50` through `100`.

## Middleware

Every HTTP request passes through middleware that:

1. Records the start time.
2. Executes the endpoint.
3. Calculates elapsed time.
4. Prints the endpoint and execution time.
5. Adds the custom response header.

Example console output:

```text
PATCH /devices/101/state completed in 8.45 ms
```

Response header:

```text
X-Process-Time: 8.45 ms
```

The header is also present on handled application errors.

## Latest 10 logs

Each device stores logs newest-first. Whenever a new state change occurs, the new log is inserted at the beginning and the list is trimmed to 10 entries.

Therefore each device retains only its latest 10 state changes.

## Error handling

| Situation | Status |
|---|---:|
| Device registered | 201 |
| Duplicate device ID | 400 |
| Invalid device state | 400 |
| Device not found | 404 |
| Invalid Enum/request data | 422 |
| Device deleted | 204 |

## Tests

Run:

```powershell
pytest -q
```

Tests cover:

- Device registration
- Duplicate ID validation
- Device type Enum validation
- Case-insensitive room filtering
- State changes
- State-change logs
- Latest 10 logs
- Bonus device-state validation
- Missing devices
- Device deletion
- Middleware response header

## Submission

Create exactly one ZIP:

```text
StudentName_Domos.zip
```

Do not include:

- `.venv`
- `venv`
- `__pycache__`
- `.pytest_cache`

Submit only the ZIP through the LMS.
