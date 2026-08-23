from collections import defaultdict
from .models import Device, DeviceLog

class DeviceStore:
    def __init__(self):
        self.devices: dict[int, Device] = {}
        self.logs: dict[int, list[DeviceLog]] = defaultdict(list)
        self.next_log_id = 1

    def add_device(self, device: Device):
        self.devices[device.id] = device

    def delete_device(self, device_id: int):
        self.devices.pop(device_id, None)
        self.logs.pop(device_id, None)

    def add_log(self, device_id: int, old_state: str, new_state: str):
        log = DeviceLog(
            id=self.next_log_id,
            device_id=device_id,
            old_state=old_state,
            new_state=new_state,
            timestamp=__import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ),
        )
        self.next_log_id += 1
        self.logs[device_id].insert(0, log)
        self.logs[device_id] = self.logs[device_id][:10]
        return log
