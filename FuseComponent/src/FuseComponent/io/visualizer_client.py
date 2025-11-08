"""
This module provides a ZeroMQ publisher client to send string data
to subscribers over a TCP socket.

The `SenderClient` class manages the lifecycle of the ZeroMQ context
and socket, allowing initialization, publishing, and clean shutdown.
"""

import zmq

from FuseComponent.config import get_settings
from FuseComponent.logging import log_error, Source, log_debug, log_info

settings = get_settings()

class SenderClient:
    """
    ZeroMQ publisher client to broadcast string data over a TCP endpoint.

    Attributes:
        context (zmq.Context | None): The ZeroMQ context used for socket management.
        socket (zmq.Socket | None): The ZeroMQ PUB socket for publishing messages.
        endpoint (str): The TCP address where the socket is bound.
    """

    context: zmq.Context | None
    socket: zmq.Socket | None
    endpoint: str

    def __init__(self):
        """
        Initializes a new SenderClient instance.

        Sets up internal variables for context and socket as None,
        and prepares the TCP endpoint from configuration settings.
        """
        self.context = None
        self.socket = None
        self.endpoint = f"tcp://{settings.HOSTNAME}:{settings.PORT}"

    def initialize(self):
        """
        Initializes and binds the ZeroMQ PUB socket.

        - Shuts down any existing context and socket before reinitialization.
        - Creates a new ZeroMQ context.
        - Creates a PUB socket with zero linger timeout (no blocking on close).
        - Binds the socket to the configured TCP endpoint.
        - Logs the successful startup.
        """
        self.shutdown()
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PUB) # Publish
        self.socket.setsockopt(zmq.LINGER, 0) # If the socket is closed, it will not wait for still pending messages -> messages may be lost
        self.socket.bind(self.endpoint)
        log_info(Source.client_visualizer, f"Sender is now publishing under {self.endpoint}")

    def publish(self, data: str):
        """
        Publishes a string message to all subscribers.

        :param data: The string data to be sent.
        """
        try:
            self.socket.send_string(data)
        except zmq.ZMQError as e:
            log_error(Source.client_visualizer, f"An error occurred while publishing data: {e}!")
        except TypeError as e:
            log_error(Source.client_visualizer, f"Not able to send given data: {e}!")

    def shutdown(self):
        """
        Shuts down the ZeroMQ socket and context cleanly.
        """
        if self.socket is not None:
            self.socket.close()
            self.socket = None
            log_debug(Source.client_visualizer, "Existing sender socket closed!")
        if self.context is not None:
            self.context.term()
            self.context = None
            log_debug(Source.client_visualizer, "Existing sender context closed!")