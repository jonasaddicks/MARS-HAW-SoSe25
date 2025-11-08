"""
Parser utilities for camera and projection matrix data.

This module provides helper functions to parse dictionaries (typically deserialized JSON)
into domain objects such as `Camera`, `Sensor`, and `ProjectionMatrix`.
"""

from json import JSONDecodeError

from .camera import Camera
from .camera import Sensor
from .projection_matrix import ProjectionMatrix
from FuseComponent.logging import log_debug, Source, log_error


def parse_sensor(sensor_dict: dict) -> Sensor:
    """
    Parses a dictionary representing a single sensor into a Sensor object.

    :param sensor_dict: Dictionary with keys 'type', 'id', and 'name'.
    :return: Sensor: A Sensor instance populated from the dictionary.
    """
    return Sensor(
        type=sensor_dict["type"],
        id=sensor_dict["id"],
        name=sensor_dict["name"],
    )

def parse_camera(data: dict) -> Camera | None:
    """
    Parses a dictionary representing a camera into a Camera object.

    :param data: Dictionary expected to contain keys 'registeredAt', 'ip', 'id', and 'sensors'.
    :return: Camera | None: Parsed Camera object or None if JSON decoding failed.
    """
    log_debug(Source.parser_cameras, "Parsing camera in JSON dictionary.")
    try:
        # data = json.loads(json_data)
        sensors = [parse_sensor(s) for s in data["sensors"]]
        return Camera(
            registered_at=data["registeredAt"],
            ip=data["ip"],
            id=data["id"],
            sensors=sensors
        )
    except JSONDecodeError as e:
        log_error(Source.parser_cameras, f"An error occurred while parsing the camera: {e}")
        return None
    except KeyError as e:
        log_error(Source.parser_cameras, f"Missing field while parsing camera: {e}")
        return None

def parse_projection_matrix(data: dict) -> ProjectionMatrix | None:
    """
    Parses a dictionary representing a projection matrix into a ProjectionMatrix object.

    :param data: Dictionary expected to contain keys 'status', 'message', and nested 'data'.
    :return: ProjectionMatrix | None: Parsed ProjectionMatrix object or None on failure.
    """
    log_debug(Source.parser_cameras, "Parsing projection matrix in JSON dictionary.")
    try:
        # data = json.loads(json_data)
        return ProjectionMatrix(
            status=data["status"],
            message=data["message"],
            client_id=data["data"]["clientId"],
            sensor_id=data["data"]["sensorId"],
            matrix=data["data"]["matrix"]
        )
    except JSONDecodeError as e:
        log_error(Source.parser_cameras, f"An error occurred while parsing the projection matrix: {e}")
        return None