from enum import Enum


class Source(Enum):
    """
    Enumeration of logging sources used for categorizing log messages.

    Each member represents a distinct component or subsystem within the application,
    enabling structured and consistent logging across modules.

    Members:
        core: Core processing logic.
        config: Configuration-related operations.
        parser_cameras: Camera data parsing module.
        parser_joints: Joint data parsing module.
        client_rest: REST API client communications.
        client_visualizer: Visualization client.
        joint_receiver: Component receiving joint data packages.
        triangulator: Triangulation processing module.
        logger: Logging system itself.
    """
    core = 'CORE'
    config = 'CONFIG'
    parser_cameras = 'PARSER_CAMERAS'
    parser_joints= 'PARSER_JOINTS'
    client_rest = 'CLIENT_REST'
    client_visualizer = 'CLIENT_VISUALIZER'
    joint_receiver = 'JOINT_RECEIVER'
    triangulator = 'TRIANGULATOR'
    logger = 'LOGGER'

    def __str__(self):
        return self.value