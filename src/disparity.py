import cv2
import numpy as np


class StereoDisparity:

    def __init__(self, Q):

        self.Q = Q

        # StereoSGBM configuration
        self.min_disparity = 0
        self.num_disparities = 128
        self.block_size = 5

        self.matcher = cv2.StereoSGBM_create(
            minDisparity=self.min_disparity,
            numDisparities=self.num_disparities,
            blockSize=self.block_size,

            P1=8 * 1 * self.block_size ** 2,
            P2=32 * 1 * self.block_size ** 2,

            disp12MaxDiff=1,
            uniquenessRatio=10,
            speckleWindowSize=100,
            speckleRange=2,

            preFilterCap=31,
            mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY
        )

        # Right matcher
        self.right_matcher = cv2.ximgproc.createRightMatcher(
            self.matcher
        )

        # WLS filter
        self.wls_filter = cv2.ximgproc.createDisparityWLSFilter(
            matcher_left=self.matcher
        )

        self.wls_filter.setLambda(8000)
        self.wls_filter.setSigmaColor(1.5)

    def compute(self, left, right):

        gray_left = cv2.cvtColor(
            left, cv2.COLOR_BGR2GRAY
        )

        gray_right = cv2.cvtColor(
            right, cv2.COLOR_BGR2GRAY
        )

        # Calculate left and right disparity
        disp_left = self.matcher.compute(
            gray_left, gray_right
        )

        disp_right = self.right_matcher.compute(
            gray_right, gray_left
        )

        # Apply WLS filtering
        disp_filtered = self.wls_filter.filter(
            disp_left,
            gray_left,
            None,
            disp_right
        )

        # Convert fixed-point disparity to pixel units
        disparity = disp_filtered.astype(
            np.float32
        ) / 16.0

        # Valid disparity mask
        valid_mask = disparity > self.min_disparity

        # Reconstruct 3D coordinates
        xyz = cv2.reprojectImageTo3D(
            disparity,
            self.Q
        )

        # Remove invalid depth
        xyz[~valid_mask] = np.nan

        # Disparity visualization
        disparity_visual = np.zeros(
            disparity.shape,
            dtype=np.uint8
        )

        if np.any(valid_mask):

            values = disparity[valid_mask]

            min_value = np.percentile(values, 5)
            max_value = np.percentile(values, 95)

            if max_value > min_value:

                normalized = np.clip(
                    (disparity - min_value) /
                    (max_value - min_value),
                    0,
                    1
                )

                disparity_visual = (
                    normalized * 255
                ).astype(np.uint8)

        disparity_color = cv2.applyColorMap(
            disparity_visual,
            cv2.COLORMAP_JET
        )

        return disparity, disparity_color, xyz