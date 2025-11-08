"""
Receiver client for handling incoming ZeroMQ messages containing skeleton joint data.

This component connects to a publisher endpoint and listens for serialized JSON messages
representing joint data packages. These packages are parsed and forwarded to the core system.
"""

import json
import time
import zmq

from typing import TYPE_CHECKING
from FuseComponent.config import get_settings
if TYPE_CHECKING:
    from FuseComponent.core import Core
from FuseComponent.dto import JointDataPackage
from FuseComponent.dto.joint_stream_data.joint_stream_parser import parse_joint_data_package
from FuseComponent.logging import log_debug, Source, log_info, log_error

settings = get_settings()

class ReceiverClient:
    """
    A ZeroMQ client that subscribes to incoming joint data over TCP.

    This class handles socket initialization, message reception, decoding, and forwarding
    of parsed `JointDataPackage` objects to the system core.
    """

    context: zmq.Context | None
    socket: zmq.Socket | None
    endpoint: str

    def __init__(self):
        """
        Initializes a new ReceiverClient instance.
        """
        self.context = None
        self.socket = None
        self.endpoint = f"tcp://{settings.ADDRESS_SKELETON}"

    def initialize(self):
        """
        Initializes and connects the ZMQ subscriber socket.
        Replaces any existing socket or context with a new one.
        """
        self.shutdown()
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.SUB) # Subscribe
        self.socket.setsockopt(zmq.LINGER, 0) # If the socket is closed, it will not wait for still pending messages -> messages may be lost
        self.socket.connect(self.endpoint)
        self.socket.setsockopt_string(zmq.SUBSCRIBE, "") # Subscribe to all topics
        log_info(Source.joint_receiver, f"Receiver is now connected to {self.endpoint}")

    def receive_loop(self, core: 'Core'):
        """
        Starts an infinite receive loop to handle incoming messages.

        :param core: The system core that handles the processing of parsed data packages.
        """
        while True:
            try:
                data_bytes = self.socket.recv()
                data_string = data_bytes.decode(settings.ENCODING)
                log_info(Source.joint_receiver, "Data package received.")
                start_stamp = time.perf_counter()
                data: JointDataPackage = parse_joint_data_package(json.loads(data_string))
                end_stamp = time.perf_counter()
                log_debug(Source.joint_receiver, f"Took {end_stamp - start_stamp:.6f}s to parse package.")
                core.process_package(data) # processing the received data package in the core component

            except zmq.ZMQError as e:
                log_error(Source.joint_receiver, f"An error occurred while receiving data: {e}!")
                break
            except json.JSONDecodeError as e:
                log_error(Source.joint_receiver, f"Failed to decode JSON: {e}!")
            except Exception as e:
                log_error(Source.joint_receiver, f"Unexpected error: {e}!")

    def shutdown(self):
        """
        Shuts down and cleans up any open socket and context.
        """
        if self.socket is not None:
            self.socket.close()
            self.socket = None
            log_debug(Source.joint_receiver, "Existing receiver socket closed!")
        if self.context is not None:
            self.context.term()
            self.context = None
            log_debug(Source.joint_receiver, "Existing receiver context closed!")