import uuid
import pytest
from fastapi.testclient import TestClient
from app.main import app, store

@pytest.fixture(autouse=True)
def reset_store():
    store.devices.clear()
    store.logs.clear()
    store.next_log_id = 1

@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client

def device_payload(device_id=101, **overrides):
    data = {
        "id": device_id,
        "name": "Living Light",
        "type": "light",
        "room": "Living Room",
        "state": "off",
    }
    data.update(overrides)
    return data

def test_register_device(client):
    response = client.post("/devices", json=device_payload())
    assert response.status_code == 201
    assert response.json()["id"] == 101
    assert "X-Process-Time" in response.headers

def test_duplicate_device_id(client):
    client.post("/devices", json=device_payload())
    response = client.post("/devices", json=device_payload())
    assert response.status_code == 400

def test_enum_validation(client):
    response = client.post(
        "/devices",
        json=device_payload(type="washing_machine"),
    )
    assert response.status_code == 422

def test_case_insensitive_room_filter(client):
    client.post("/devices", json=device_payload())
    client.post(
        "/devices",
        json=device_payload(
            device_id=102,
            name="Bedroom Fan",
            type="fan",
            room="Bedroom",
            state="off",
        ),
    )
    response = client.get("/devices?room=lIvInG rOoM")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 101

def test_state_change_creates_log(client):
    client.post("/devices", json=device_payload())
    response = client.patch(
        "/devices/101/state",
        json={"state": "on"},
    )
    assert response.status_code == 200
    assert response.json()["state"] == "on"

    logs = client.get("/devices/101/logs")
    assert logs.status_code == 200
    assert len(logs.json()) == 1
    assert logs.json()[0]["old_state"] == "off"
    assert logs.json()[0]["new_state"] == "on"

def test_only_latest_ten_logs(client):
    client.post("/devices", json=device_payload())

    states = ["on", "off"] * 6
    for state in states:
        client.patch("/devices/101/state", json={"state": state})

    logs = client.get("/devices/101/logs").json()
    assert len(logs) == 10

    # Newest first.
    assert logs[0]["new_state"] == states[-1]

def test_bonus_state_validation(client):
    response = client.post(
        "/devices",
        json=device_payload(type="lock", state="on"),
    )
    assert response.status_code == 400

    response = client.post(
        "/devices",
        json=device_payload(
            device_id=103,
            type="thermostat",
            state="23.5",
        ),
    )
    assert response.status_code == 201

    invalid = client.patch(
        "/devices/103/state",
        json={"state": "hot"},
    )
    assert invalid.status_code == 400

def test_missing_device(client):
    response = client.patch("/devices/9999/state", json={"state": "on"})
    assert response.status_code == 404

    response = client.get("/devices/9999/logs")
    assert response.status_code == 404

def test_delete_device(client):
    client.post("/devices", json=device_payload())
    response = client.delete("/devices/101")
    assert response.status_code == 204

    response = client.get("/devices/101/logs")
    assert response.status_code == 404

def test_middleware_header_on_error_too(client):
    response = client.get("/devices/9999/logs")
    assert response.status_code == 404
    assert "X-Process-Time" in response.headers
