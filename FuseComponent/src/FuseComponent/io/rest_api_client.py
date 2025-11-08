"""
This module provides an asynchronous client for fetching and updating active camera data
and corresponding projection matrices from a RESTful calibration server.

The `RestApiClient` class manages periodic updates and provides static methods to retrieve
and parse remote calibration data into structured DTOs (Camera, ProjectionMatrix).
"""

import asyncio
import time

import requests

from FuseComponent.config import get_settings
from FuseComponent.dto import Camera, ProjectionMatrix, parse_projection_matrix, parse_camera
from FuseComponent.logging import log_info, Source, log_debug, log_warning, log_error

settings = get_settings()

class RestApiClient:
    """
    Asynchronous client for polling camera and calibration data from a REST API.

    Attributes:
        active_cameras (dict[int, tuple[Camera, ProjectionMatrix]]):
            Dictionary of currently active cameras and their projection matrices.
            Keyed by camera ID.
    """

    active_cameras: dict[int, tuple[Camera, ProjectionMatrix]] # containing all active cameras and their corresponding projection matrices

    def __init__(self):
        """
        Initializes a new instance of RestApiClient.
        """
        self.active_cameras = {}

    async def periodic_update(self):
        """
       Periodically updates the active camera list and their projection matrices.

       This method should be run as a background asyncio task.
       It suspends between updates based on the configured update interval.
       """
        while True:
            await asyncio.sleep(settings.CAMERAS_UPDATE_RATE)  # Suspending task while not blocking resources (NOTE -> this is not active waiting)
            log_info(Source.client_rest, "Updating cameras")
            success: bool = await self.update_cameras() # Execute task
            if success:
                log_info(Source.client_rest, "Successfully updated cameras.")
            else:
                log_warning(Source.client_rest, "Cameras could not be updated.")

    async def update_cameras(self) -> bool:
        """
            Updates the internal dictionary of active cameras and their projection matrices.

            :return: bool: True if cameras were successfully updated, False otherwise.
            """
        cameras: list[Camera] = self.get_cameras() # fetch active cameras
        if cameras is None:
            log_debug(Source.client_rest, "Cameras could not be retrieved - 'cameras' is None.")
            return False
        if len(cameras) == 0:
            log_debug(Source.client_rest, "Cameras could not be retrieved - 'cameras' is empty.")
            return False

        for camera in cameras:
            camera_id: int = camera.id
            # TODO - technically a camera object can have multiple sensors with different ids, but
            # TODO - in the current setup we can assume that every camera has one sensor with the id 0
            projection_matrix: ProjectionMatrix = self.get_matrix(camera_id, 0) # fetch projection matrix for the current camera

            self.active_cameras[camera_id] = (camera, projection_matrix) # put tuple into the dictionary with camera_id being the key
            if camera_id in self.active_cameras:
                log_info(Source.client_rest, f"Camera {camera_id} was overwritten.")
            else:
                log_info(Source.client_rest, f"Camera {camera_id} was created.")
        return True

    @staticmethod
    def get_cameras() -> list[Camera] | None:
        """
        Retrieves the list of active cameras from the calibration REST API.

        :return: list[Camera] | None: List of parsed `Camera` objects if successful, None otherwise.
        """
        try:
            response = requests.get(f"http://{settings.ADDRESS_CALIBRATION}/clients", timeout=5)
            log_debug(Source.client_rest, "Requesting '/clients'")
            response.raise_for_status() # Check for success

            raw_data = response.json()
            cameras: list[Camera] = []

            for key, camera_data in raw_data.items():
                try:
                    start_stamp = time.perf_counter()
                    camera = parse_camera(camera_data)
                    end_stamp = time.perf_counter()
                    log_debug(Source.client_rest, f"Took {end_stamp - start_stamp:.6f}s to parse camera {camera.id}.")
                    cameras.append(camera)
                except Exception as e:
                    log_error(Source.client_rest, f"Could not parse clients: {e}")
            return cameras
        except requests.RequestException as e:
            log_error(Source.client_rest, f"Could not send GET request: {e}")
            return None

    @staticmethod
    def get_matrix(client_id: int, sensor_id: int) -> ProjectionMatrix | None:
        """
        Retrieves the projection matrix for a specific camera sensor.

        :param client_id: The unique ID of the camera client.
        :param sensor_id: The ID of the sensor for which the projection matrix is requested.
        :return: ProjectionMatrix | None: Parsed projection matrix if successful, None otherwise.
        """
        try:
            response = requests.get(f"http://{settings.ADDRESS_CALIBRATION}/client/{client_id}/sensor/{sensor_id}/projection-matrix", timeout=5)
            log_debug(Source.client_rest, f"Requesting '/client/{client_id}/sensor/{sensor_id}/projection-matrix'")
            response.raise_for_status() # Check for success

            try:
                start_stamp = time.perf_counter()
                matrix: ProjectionMatrix = parse_projection_matrix(response.json())
                end_stamp = time.perf_counter()
                log_debug(Source.client_rest, f"Took {end_stamp - start_stamp:.6f}s to parse matrix {matrix.client_id}.")
                return matrix
            except Exception as e:
                log_error(Source.client_rest, f"Could not parse projection matrix: {e}")
                return None
        except requests.RequestException as e:
            log_error(Source.client_rest, f"Could not send GET request: {e}")
            return None