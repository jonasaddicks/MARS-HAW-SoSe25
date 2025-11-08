# src/FuseComponent/core/data_fusion.py

"""
FuseComponent Core Module – Data Fusion Logic

This module coordinates the camera update loop, data reception, and fusion of multi-camera skeleton data
into a single 3D skeleton. It acts as the main runtime of the system.

Key Responsibilities:
- Periodically updating camera calibration data via REST
- Receiving incoming skeleton data from multiple camera clients
- Triangulating skeletons into 3D space based on projection matrices
- Sending fused 3D skeletons to the output (e.g., for visualization or storage)
"""

import asyncio
import time

from FuseComponent.config import get_settings
from FuseComponent.dto import JointDataPackage, Skeleton, ProjectionMatrix
from FuseComponent.io import ReceiverClient, RestApiClient, SenderClient
from FuseComponent.logging import log_info, Source, log_debug, log_error, log_warning
from FuseComponent.triangulation import triangulate_skeleton

settings = get_settings()

async def main():
    """
    Main coroutine to start the core data fusion logic.
    """
    log_info(Source.core, "Starting application...")
    core: Core = Core()
    await core.initialize_async()

def cli_main():
    """
    CLI entry point for launching the application.
    """
    asyncio.run(main())

class Core:
    """
    Main orchestrator class of the FuseComponent.

    This class handles:
    - Initializing all clients (REST, receiver, sender)
    - Periodically updating camera information
    - Running the receiver loop and handling incoming joint data
    - Performing skeleton triangulation and sending fused output
    """

    update_cameras_task: asyncio.Task
    rest_api_client: RestApiClient
    receiver: ReceiverClient
    sender: SenderClient

    def __init__(self):
        """
        Constructor for the Core class.
        """
        pass

    async def initialize_async(self):
        """
        Asynchronously initializes all components and enters the data fusion loop.
        """

        # Initialize REST API client to fetch camera data
        self.rest_api_client = RestApiClient()  # Create REST client
        log_debug(Source.core, "Initial call to setup cameras...")

        # Fetch initial camera calibration and status
        success: bool = await self.rest_api_client.update_cameras()  # Initial call to set up cameras
        if not success:
            log_error(Source.core, "Initial call to setup cameras failed. Shutting down...")
            return

        # Start the periodic update task for cameras
        self.update_cameras_task = asyncio.create_task(self.rest_api_client.periodic_update())  # start periodic update task
        log_info(Source.core, f"Periodic update of cameras scheduled every {settings.CAMERAS_UPDATE_RATE} seconds.")

        # Initialize ZeroMQ receiver client
        log_debug(Source.core, "Starting and initializing receiver...")
        self.receiver = ReceiverClient()
        self.receiver.initialize()
        if self.receiver is None:
            log_error(Source.core, "Initialization of Receiver failed! Shutting down...")
            return

        # Initialize ZeroMQ sender client
        log_debug(Source.core, "Starting and initializing sender...")
        self.sender = SenderClient()
        self.sender.initialize()
        if self.sender is None:
            log_warning(Source.core, "Initialization of sender failed!")
            return

        # Start receiving and processing loop
        self.receiver.receive_loop(self) # Run receiver loop to act on event

        # Graceful shutdown
        self.receiver.shutdown() # Shutdown connections
        self.sender.shutdown() # Shutdown connections

    def process_package(self, data: JointDataPackage):
        """
        Processes an incoming JointDataPackage, performs triangulation, and publishes the 3D skeleton.

        :param data: Data (JointDataPackage): The package containing multi-camera 2D skeletons and metadata.

        Notes:
            - The current implementation assumes a single skeleton per camera per frame.
            - Joints with low confidence scores are currently not filtered.
            - Timestamps are not yet used to sort or buffer packages.
        """

        # --- TODO BLOCK: Known Limitations ---
        # 1. No timestamp-based ordering of packages (race conditions possible)
        # 2. Assumes exactly one skeleton per frame which is the same for all frames (not robust for multiple persons)
        # 3. No handling of missing or unreliable joints (low confidence)
        # --------------------------------------

        skeleton_list: list[Skeleton] = []
        projection_matrix_list: list[ProjectionMatrix] = []
        for frame in data.frames:
            # Retrieve skeleton from the current camera frame
            temp_skeleton: Skeleton = frame.skeletons[0]
            if frame.client_id in self.rest_api_client.active_cameras:
                temp_projection_matrix: ProjectionMatrix = self.rest_api_client.active_cameras.get(frame.client_id)[1]  # Get projection matrix from current camera
            else:
                log_warning(Source.core, f"Skeleton {frame.client_id} does not have a corresponding projection matrix!")
                continue # Continue if no corresponding projection matrix is available for the current frame
            skeleton_list.append(temp_skeleton)
            projection_matrix_list.append(temp_projection_matrix)
        try:
            start_stamp = time.perf_counter()
            skeleton_3d: Skeleton = triangulate_skeleton(skeleton_list, projection_matrix_list)
            end_stamp = time.perf_counter()
            log_debug(Source.parser_joints, f"Took {end_stamp - start_stamp:.6f}s to triangulate package with timestamp {data.timeStamp}.")
        except ValueError as e:
            log_error(Source.core, f"Could not translate projection matrix: {e}.")
            return
        log_info(Source.core, f"Sending triangulated Skeleton with timestamp {data.timeStamp}.")
        self.sender.publish(Skeleton.serialize(skeleton_3d)) # TODO - Additionally the skeleton should include the timestamp of the JointDataPackage


if __name__ == '__main__':
    cli_main()