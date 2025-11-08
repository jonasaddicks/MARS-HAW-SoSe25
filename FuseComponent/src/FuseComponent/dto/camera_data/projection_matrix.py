"""
Data model for projection matrices used in 3D triangulation or geometric transformations.

This class encapsulates both metadata (e.g., status, message) and the projection matrix itself.
It includes functionality to convert the matrix to a NumPy array for numerical operations.
"""

from dataclasses import dataclass

import numpy as np


@dataclass
class ProjectionMatrix:
    """
    Represents a 3x4 camera projection matrix with additional metadata.

    Attributes:
        status (str): Status message.
        message (str): -
        client_id (int): Unique identifier for the client (e.g., camera or sensor system).
        sensor_id (int): Unique identifier for the physical sensor.
        matrix (List[List[float]]): 3x4 nested list representing the projection matrix.
    """
    status: str
    message: str
    client_id: int
    sensor_id: int
    matrix: list[list[float]]

    @staticmethod
    def to_numpy_projection_matrix(projection_matrix: 'ProjectionMatrix') -> np.ndarray:
        """
        Converts the projection matrix to a NumPy array of shape (3, 4).

        :param projection_matrix: The instance containing the matrix to convert.
        :return: np.ndarray: A NumPy array of shape (3, 4), dtype float64.
        """
        np_matrix = np.array(projection_matrix.matrix, dtype=np.float64)

        if np_matrix.shape != (3, 4):
            raise ValueError(f"invalid format: expected (3, 4), got: {np_matrix.shape}")

        return np_matrix