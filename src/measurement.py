import numpy as np


def get_3d_point(xyz, disparity, x, y, radius=4):

    height, width = disparity.shape

    # Check image boundary
    if x < 0 or x >= width or y < 0 or y >= height:
        return None

    # Extract a small neighborhood
    x1 = max(0, x - radius)
    x2 = min(width, x + radius + 1)

    y1 = max(0, y - radius)
    y2 = min(height, y + radius + 1)

    depth_patch = disparity[y1:y2, x1:x2]
    point_patch = xyz[y1:y2, x1:x2]

    # Valid disparity
    valid = (
        (depth_patch > 0) &
        np.isfinite(point_patch).all(axis=2)
    )

    valid_points = point_patch[valid]

    if len(valid_points) == 0:
        return None

    # Median coordinates reduce noise
    point_3d = np.median(
        valid_points,
        axis=0
    )

    return point_3d


def measure_distance(point1, point2):

    if point1 is None or point2 is None:
        return None

    distance = np.linalg.norm(
        point2 - point1
    )

    return float(distance)


def measure_from_pixels(
    xyz,
    disparity,
    pixel1,
    pixel2
):

    point1 = get_3d_point(
        xyz,
        disparity,
        pixel1[0],
        pixel1[1]
    )

    point2 = get_3d_point(
        xyz,
        disparity,
        pixel2[0],
        pixel2[1]
    )

    return measure_distance(point1, point2)