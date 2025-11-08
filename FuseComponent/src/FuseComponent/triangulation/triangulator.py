import numpy as np

from FuseComponent.dto import Skeleton, ProjectionMatrix, Joint3D, Joint2D, JointKey
from FuseComponent.logging import log_debug, Source


def triangulate_skeleton(
        skeletons: list[Skeleton],
        projection_matrices: list[ProjectionMatrix]
    ) -> Skeleton | None:
    """
    Triangulates a 3D skeleton from multiple 2D skeleton observations and their corresponding projection matrices.

    This function takes multiple 2D skeletons observed from different camera perspectives and their associated
    projection matrices, and reconstructs a 3D skeleton by triangulating each joint using multi-view geometry.


    :param skeletons: skeletons (list[Skeleton]): List of 2D skeletons captured from different cameras. Each skeleton contains 2D joint coordinates.
    :param projection_matrices: projection_matrices (list[ProjectionMatrix]): List of projection matrices corresponding to each camera view.
    :return: Skeleton | None: A new Skeleton object containing 3D joint coordinates triangulated from the inputs. Returns None if triangulation is not possible due to invalid inputs.

    Notes:
        - Triangulation requires at least two camera views.
        - The projection matrices must have the same number of camera views.
        - Joints without observations in any view are skipped.
        - Confidence for each 3D joint is set to 1.0 (placeholder).
    """

    if skeletons is None or len(skeletons) < 2:
        raise ValueError("'skeletons' must contain at least 2 skeletons.")

    if projection_matrices is None or len(projection_matrices) < 2:
        raise ValueError("'projection_matrices' must contain at least 2 projection matrices.")

    if len(projection_matrices) != len(skeletons):
        raise ValueError("'projection_matrices' and 'skeletons' must have the same length.")


    np_matrices: list[np.ndarray] = [ProjectionMatrix.to_numpy_projection_matrix(pmat) for pmat in projection_matrices]

    joints: dict[JointKey, Joint3D] = {}
    for joint in [j for j in JointKey if j != JointKey.NoJoint]: # Joint 1 to 17
        corresponding_points_in_joint: list[np.ndarray] = []

        for skel in skeletons:
            joint_2d: Joint2D = skel.joints.get(joint)
            if joint_2d is None:
                log_debug(Source.triangulator, f"Joint {joint.name} is none.")
                continue # should not happen but you never know
            point = np.array([joint_2d.x, joint_2d.y])
            corresponding_points_in_joint.append(point)

        # Triangulate only with >= 2 perspectives
        if len(skeletons) >= 2:
            log_debug(Source.triangulator, f"Triangulate joint {joint.name} with {len(skeletons)} perspectives. -> {corresponding_points_in_joint}")
            triangulated_point: np.ndarray = triangulate_multiview_point(corresponding_points_in_joint, np_matrices)
            joint_3d = Joint3D(x=float(triangulated_point[0]), y=float(triangulated_point[1]), z=float(triangulated_point[2]), confidence=1.0)
            joints[joint] = joint_3d
        else:
            log_debug(Source.triangulator, f"Less than 2 perspectives for {joint.name}.")
    return Skeleton('0', joints)

def triangulate_multiview_point(
        points: list[np.ndarray],
        projection_matrices: list[np.ndarray],
    ) -> np.ndarray:
    """
    Triangulates a 3D point from multiple 2D observations and their corresponding projection matrices using
    the Direct Linear Transform (DLT) algorithm.

    :param points: points (list[np.ndarray]): List of 2D points (shape (2,)) observed in different camera views.
    :param projection_matrices: projection_matrices (list[np.ndarray]): List of 3x4 projection matrices for each camera.
    :return: np.ndarray: Triangulated 3D point as an array of shape (3,).

    Method:
        Constructs a linear system based on the projection equations from each view,
        then solves it using Singular Value Decomposition (SVD).
        The 3D point is retrieved from the homogeneous solution vector.
    """
    tri = []
    for pt, P in zip(points, projection_matrices):
        x, y = pt[0], pt[1]
        tri.append(x * P[2, :] - P[0, :])
        tri.append(y * P[2, :] - P[1, :])

    tri = np.array(tri)
    _, _, Vt = np.linalg.svd(tri)
    X = Vt[-1]
    X /= X[3]
    return X[:3]