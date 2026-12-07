
import cv2
import numpy as np


class StereoRectifier:
    def __init__(self, calibration_path):
        # Load calibration YAML
        fs = cv2.FileStorage(
            calibration_path,
            cv2.FILE_STORAGE_READ
        )

        if not fs.isOpened():
            raise FileNotFoundError(
                f"Calibration file tidak ditemukan: {calibration_path}"
            )

        # Intrinsic parameters
        self.K_left = fs.getNode("mtx_left").mat()
        self.D_left = fs.getNode("dist_left").mat()

        self.K_right = fs.getNode("mtx_right").mat()
        self.D_right = fs.getNode("dist_right").mat()

        # Stereo parameters
        self.R1 = fs.getNode("R1").mat()
        self.R2 = fs.getNode("R2").mat()
        self.P1 = fs.getNode("P1").mat()
        self.P2 = fs.getNode("P2").mat()

        # Calibration image resolution
        self.image_size = (
            int(fs.getNode("image_size").mat()[0][0]),
            int(fs.getNode("image_size").mat()[1][0])
        )

        fs.release()

        self.width, self.height = self.image_size

        # Generate rectification maps
        self.map_left_x, self.map_left_y = (
            cv2.initUndistortRectifyMap(
                self.K_left,
                self.D_left,
                self.R1,
                self.P1,
                self.image_size,
                cv2.CV_32FC1
            )
        )

        self.map_right_x, self.map_right_y = (
            cv2.initUndistortRectifyMap(
                self.K_right,
                self.D_right,
                self.R2,
                self.P2,
                self.image_size,
                cv2.CV_32FC1
            )
        )

    def rectify(self, left_frame, right_frame):

        # Resize input to calibration resolution
        left_frame = cv2.resize(
            left_frame, self.image_size
        )

        right_frame = cv2.resize(
            right_frame, self.image_size
        )

        # Apply rectification
        left_rectified = cv2.remap(
            left_frame,
            self.map_left_x,
            self.map_left_y,
            cv2.INTER_LINEAR
        )

        right_rectified = cv2.remap(
            right_frame,
            self.map_right_x,
            self.map_right_y,
            cv2.INTER_LINEAR
        )

        return left_rectified, right_rectified