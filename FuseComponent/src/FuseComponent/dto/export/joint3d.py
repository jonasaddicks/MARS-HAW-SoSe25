"""
Data model for a 3D joint used in any representation of a point in 3D space.
"""

from dataclasses import dataclass

from FuseComponent.dto.joint_stream_data import Joint2D


@dataclass
class Joint3D(Joint2D):
    """
    Represents a 3D joint extending the 2D joint with a Z-axis.

    Attributes:
        z (float): Depth value.
    """
    z: float

    def __init__(self, x: float, y: float, z: float, confidence: float):
        self.x = x
        self.y = y
        self.z = z
        self.confidence = confidence

    def __str__(self):
        return f'"x":{self.x}, "y":{self.y}, "z":{self.z}, "confidence":{self.confidence}'