import json

from dataclasses import dataclass
from enum import Enum

from .joint2d import Joint2D

class JointKey(Enum):
    """
    Enum representing key points on a human skeleton.
    """
    NoJoint = 0
    nose = 1
    left_eye = 2
    right_eye = 3
    left_ear = 4
    right_ear = 5
    left_shoulder = 6
    right_shoulder = 7
    left_elbow = 8
    right_elbow = 9
    left_wrist = 10
    right_wrist = 11
    left_hip = 12
    right_hip = 13
    left_knee = 14
    right_knee = 15
    left_ankle = 16
    right_ankle = 17

    @staticmethod
    def parse_key(key: str) -> "JointKey":
        """
        Safely parses a string to a JointKey enum value.

        :param key: Key to parse as a string.
        :return: Returns the corresponding JointKey. Returns NoJoint if key is invalid.
        """
        try:
            return JointKey[key]
        except KeyError:
            return JointKey.NoJoint


@dataclass
class Skeleton:
    """
    Represents a detected skeleton with associated joint positions.

    Attributes:
        skeleton_id (str): Identifier for the skeleton.
        joints (dict): Mapping of JointKey to Joint2D or Joint3D.
    """
    skeleton_id: str
    joints: dict[JointKey, Joint2D] # Joint3D extends Joint2D thus making 'skeleton' compatible with Joint3D.

    @staticmethod
    def serialize(skeleton: 'Skeleton') -> str:
        """
        Serializes a Skeleton object to a JSON string.

        :param skeleton: Skeleton object to serialize.
        :return: Serialized skeleton object.
        """
        serialized_data = {
            "skeleton_id": skeleton.skeleton_id,
            "joints": {
                key.name: json.loads('{' + str(joint) + '}')
                for key, joint in skeleton.joints.items()
            }
        }
        return json.dumps(serialized_data)