"""
Data models for camera and sensor definitions.

These data classes define the structure of sensor and camera objects,
which are typically used to represent hardware devices and their metadata
in a distributed vision system.
"""

from dataclasses import dataclass

@dataclass
class Sensor:
    """
    Represents a physical sensor (e.g., RGB or depth camera).

    Attributes:
        type (str): Type of the sensor.
        id (int): Unique identifier of the sensor.
        name (str): Name of the sensor.
    """
    type: str
    id: int
    name: str

@dataclass
class Camera:
    """
    Represents a camera device containing multiple sensors.

    Attributes:
        registered_at (int): Unix timestamp (epoch time) when the camera was registered.
        ip (str): IP address of the camera in IPv4 format.
        id (int): Unique identifier of the camera.
        sensors (List[Sensor]): List of sensors physically attached to the device.
    """
    registered_at: int
    ip: str
    id: int
    sensors: list[Sensor]