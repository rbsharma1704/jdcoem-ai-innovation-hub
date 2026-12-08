"""Offline-resilient IoT Edge Gateway telemetry validator & SQLite buffer starter (SWE-IOT-701)."""
import sqlite3
from pydantic import BaseModel, Field


class SensorPacket(BaseModel):
    device_id: str = Field(min_length=2)
    temp_c: float = Field(ge=-40.0, le=125.0)
    voltage_mv: int = Field(ge=2000, le=5500)


def init_buffer_db(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS buffer (id INTEGER PRIMARY KEY, payload TEXT, synced INTEGER DEFAULT 0)")
    return conn


if __name__ == "__main__":
    ok = SensorPacket(device_id="esp32-motor1", temp_c=31.5, voltage_mv=3310)
    print("Validated clean packet:", ok.model_dump())
