from dataclasses import dataclass

from .frame import Frame


@dataclass
class JointDataPackage:
    """
    Represents a complete data package of all frames in a stream.

    Attributes:
        timeStamp (int): Unix timestamp.
        version (str): Version of the data package format.
        frames (list): List of frames in the package.
    """
    timeStamp: int
    version: str
    frames: list[Frame]