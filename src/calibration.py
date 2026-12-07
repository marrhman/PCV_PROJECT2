import cv2
import numpy as np
import glob
import os


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LEFT_DIR = os.path.join(BASE_DIR, "calibration_images", "left")
RIGHT_DIR = os.path.join(BASE_DIR, "calibration_images", "right")

OUTPUT_DIR = os.path.join(BASE_DIR, "calibration")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "stereo_calibration.yaml")

# Number of INNER corners (not number of squares)
CHESSBOARD_SIZE = (9, 6)

# Measure the actual chessboard square size in cm
SQUARE_SIZE = 2.5

# Calibration resolution
IMAGE_SIZE = (640, 480)


# ==========================================
# PREPARE CHESSBOARD OBJECT POINTS
# ==========================================

objp = np.zeros(
    (CHESSBOARD_SIZE[0] * CHESSBOARD_SIZE[1], 3),
    np.float32
)

objp[:, :2] = np.mgrid[
    0:CHESSBOARD_SIZE[0],
    0:CHESSBOARD_SIZE[1]
].T.reshape(-1, 2)

objp *= SQUARE_SIZE

objpoints = []
imgpoints_left = []
imgpoints_right = []


# ==========================================
# LOAD IMAGE PAIRS
# ==========================================

left_images = sorted(glob.glob(os.path.join(LEFT_DIR, "*.jpg")))
right_images = sorted(glob.glob(os.path.join(RIGHT_DIR, "*.jpg")))

if not left_images or len(left_images) != len(right_images):
    raise RuntimeError("Left/right calibration image count mismatch!")

if len(left_images) < 10:
    raise RuntimeError("Please provide at least 10 image pairs.")

criteria = (
    cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

# ==========================================
# DETECT CHESSBOARD
# ==========================================

for left_path, right_path in zip(left_images, right_images):

    # Ensure filenames are paired correctly
    if os.path.basename(left_path) != os.path.basename(right_path):
        print("Filename mismatch:", left_path, right_path)
        continue

    left = cv2.imread(left_path)
    right = cv2.imread(right_path)

    if left is None or right is None:
        continue

    if left.shape[:2] != (IMAGE_SIZE[1], IMAGE_SIZE[0]):
        print("Incorrect resolution:", left_path)
        continue

    if right.shape[:2] != (IMAGE_SIZE[1], IMAGE_SIZE[0]):
        print("Incorrect resolution:", right_path)
        continue

    gray_left = cv2.cvtColor(left, cv2.COLOR_BGR2GRAY)
    gray_right = cv2.cvtColor(right, cv2.COLOR_BGR2GRAY)

    ret_left, corners_left = cv2.findChessboardCorners(
        gray_left,
        CHESSBOARD_SIZE,
        None
    )

    ret_right, corners_right = cv2.findChessboardCorners(
        gray_right,
        CHESSBOARD_SIZE,
        None
    )

    if ret_left and ret_right:

        corners_left = cv2.cornerSubPix(
            gray_left, corners_left, (11, 11), (-1, -1), criteria
        )

        corners_right = cv2.cornerSubPix(
            gray_right, corners_right, (11, 11), (-1, -1), criteria
        )

        objpoints.append(objp.copy())
        imgpoints_left.append(corners_left)
        imgpoints_right.append(corners_right)

        print("Accepted:", os.path.basename(left_path))

    else:
        print("Chessboard not detected:", os.path.basename(left_path))


if len(objpoints) < 10:
    raise RuntimeError("Not enough valid chessboard image pairs!")


# ==========================================
# INDIVIDUAL CAMERA CALIBRATION
# ==========================================

print("\nCalibrating left camera...")

ret_left, K_left, D_left, _, _ = cv2.calibrateCamera(
    objpoints,
    imgpoints_left,
    IMAGE_SIZE,
    None,
    None
)

print("Calibrating right camera...")

ret_right, K_right, D_right, _, _ = cv2.calibrateCamera(
    objpoints,
    imgpoints_right,
    IMAGE_SIZE,
    None,
    None
)


# ==========================================
# STEREO CALIBRATION
# ==========================================

print("\nPerforming stereo calibration...")

flags = cv2.CALIB_FIX_INTRINSIC

criteria_stereo = (
    cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
    100,
    1e-5
)

retval, K_left, D_left, K_right, D_right, R, T, E, F = (
    cv2.stereoCalibrate(
        objpoints,
        imgpoints_left,
        imgpoints_right,
        K_left,
        D_left,
        K_right,
        D_right,
        IMAGE_SIZE,
        criteria=criteria_stereo,
        flags=flags
    )
)


# ==========================================
# STEREO RECTIFICATION
# ==========================================

R1, R2, P1, P2, Q, roi1, roi2 = cv2.stereoRectify(
    K_left,
    D_left,
    K_right,
    D_right,
    IMAGE_SIZE,
    R,
    T,
    flags=cv2.CALIB_ZERO_DISPARITY,
    alpha=0
)


# ==========================================
# SAVE CALIBRATION YAML
# ==========================================

os.makedirs(OUTPUT_DIR, exist_ok=True)

fs = cv2.FileStorage(
    OUTPUT_FILE,
    cv2.FILE_STORAGE_WRITE
)

parameters = {
    "mtx_left": K_left,
    "dist_left": D_left,
    "mtx_right": K_right,
    "dist_right": D_right,
    "R": R,
    "T": T,
    "E": E,
    "F": F,
    "R1": R1,
    "R2": R2,
    "P1": P1,
    "P2": P2,
    "Q": Q
}

for name, value in parameters.items():
    fs.write(name, value)

fs.write("image_size", np.array(IMAGE_SIZE, dtype=np.float64).reshape(2, 1))

fs.release()

print("\nCalibration completed!")
print("Stereo RMS error:", retval)
print("Baseline:", np.linalg.norm(T), "cm")
print("Saved:", OUTPUT_FILE)
