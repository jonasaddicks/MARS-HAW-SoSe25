from json import JSONDecodeError

from .data_package import JointDataPackage
from .frame import Frame
from .skeleton import Skeleton
from .skeleton import JointKey
from .joint2d import Joint2D
from FuseComponent.logging import log_error, Source, log_warning, log_debug


def parse_joint(joint_dict: dict) -> Joint2D:
    """
    Parses a dictionary into a Joint2D instance.
    """
    return Joint2D(**joint_dict)


def parse_skeleton(skel_dict: dict) -> Skeleton:
    """
    Parses a skeleton dictionary into a Skeleton object.
    """
    joints: dict[JointKey, Joint2D] = {}

    for name, joint_data in skel_dict["joints"].items():
        key = JointKey.parse_key(name)
        if key == JointKey.NoJoint:
            log_warning(Source.parser_joints, f"'{key}' is not valid joint!")
            continue
        joints[key] = parse_joint(joint_data)
    return Skeleton(
        skeleton_id=skel_dict["skeletonId"],
        joints=joints
    )


def parse_frame(frame_dict: dict) -> Frame:
    """
    Parses a frame dictionary into a Frame object.
    """
    skeletons = [parse_skeleton(s) for s in frame_dict["skeletons"]]
    return Frame(
        client_id=frame_dict["clientId"],
        sensor_id=frame_dict["sensorId"],
        skeletons=skeletons
    )


def parse_joint_data_package(data: dict) -> JointDataPackage | None:
    """
    Parses a JSON dictionary into a JointDataPackage instance.

    :param data: Parsed JSON data.
    :return: JointDataPackage | None: Parsed object or None on failure.
    """
    log_debug(Source.parser_cameras, "Parsing joint data package in JSON dictionary.")
    try:
        # data = json.loads(json_data)
        frames = [parse_frame(f) for f in data["frames"]]
        return JointDataPackage(
            timeStamp=data["timeStamp"],
            version=data["version"],
            frames=frames
        )
    except JSONDecodeError as e:
        log_error(Source.parser_joints, f"An error occurred while parsing the data package: {e}")
        return None