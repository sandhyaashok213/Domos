class DomosError(Exception):
    status_code = 400
    code = "application_error"

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)

class DeviceNotFound(DomosError):
    status_code = 404
    code = "device_not_found"

class DuplicateDevice(DomosError):
    status_code = 400
    code = "duplicate_device"

class InvalidDeviceState(DomosError):
    status_code = 400
    code = "invalid_device_state"
