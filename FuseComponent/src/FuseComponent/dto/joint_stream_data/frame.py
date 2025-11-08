from dataclasses import dataclass

from .skeleton import Skeleton


@dataclass
class Frame:
    """
    Represents a single time step frame containing all detected skeletons.

    Attributes:
        client_id (int): ID of the client that captured the frame.
        sensor_id (int): ID of the sensor.
        skeletons (list): List of Skeletons in the frame.
    """
    client_id: int
    sensor_id: int
    skeletons: list[Skeleton]