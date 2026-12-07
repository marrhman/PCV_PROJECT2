import cv2


class StereoRectifier:

    def __init__(self, calibration_path):

        fs = cv2.FileStorage(
            calibration_path,
            cv2.FILE_STORAGE_READ
        )

        if not fs.isOpened():
            raise FileNotFoundError(calibration_path)

        self.K_left = fs.getNode("mtx_left").mat()
        self.D_left = fs.getNode("dist_left").mat()

        self.K_right = fs.getNode("mtx_right").mat()
        self.D_right = fs.getNode("dist_right").mat()

        self.R1 = fs.getNode("R1").mat()
        self.R2 = fs.getNode("R2").mat()

        self.P1 = fs.getNode("P1").mat()
        self.P2 = fs.getNode("P2").mat()

        self.Q = fs.getNode("Q").mat()

        size = fs.getNode("image_size").mat()

        self.image_size = (
            int(size[0, 0]),
            int(size[1, 0])
        )

        fs.release()

        required = [
            self.K_left, self.D_left,
            self.K_right, self.D_right,
            self.R1, self.R2,
            self.P1, self.P2, self.Q
        ]

        if any(item is None for item in required):
            raise ValueError("Incomplete calibration parameters!")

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

    def rectify(self, left, right):

        expected_width, expected_height = self.image_size

        if left.shape[1::-1] != self.image_size:
            raise ValueError("Left video resolution mismatch!")

        if right.shape[1::-1] != self.image_size:
            raise ValueError("Right video resolution mismatch!")

        left_rect = cv2.remap(
            left,
            self.map_left_x,
            self.map_left_y,
            cv2.INTER_LINEAR
        )

        right_rect = cv2.remap(
            right,
            self.map_right_x,
            self.map_right_y,
            cv2.INTER_LINEAR
        )

        return left_rect, right_rect
