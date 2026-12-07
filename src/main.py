import cv2
import time
import os
import numpy as np

from rectification import StereoRectifier
from disparity import StereoDisparity
from measurement import get_3d_point, measure_distance
from measurement_logger import MeasurementLogger


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSV_PATH = os.path.join(
    BASE_DIR,
    "output",
    "measurements",
    "measurements.csv"
)

logger = MeasurementLogger(CSV_PATH)

CALIBRATION_PATH = os.path.join(
    BASE_DIR,
    "calibration",
    "stereo_calibration.yaml"
)

LEFT_VIDEO = os.path.join(
    BASE_DIR, "videos", "left.mp4"
)

RIGHT_VIDEO = os.path.join(
    BASE_DIR, "videos", "right.mp4"
)

# ==========================================
# VIDEO INPUT
# ==========================================

# FINAL MODE: two synchronized video files
left_cap = cv2.VideoCapture(LEFT_VIDEO)
right_cap = cv2.VideoCapture(RIGHT_VIDEO)

# TEMPORARY WEBCAM TEST (Duplicate PC webcam):
#
# webcam = cv2.VideoCapture(0)
# left_cap = webcam
# right_cap = webcam

if not left_cap.isOpened() or not right_cap.isOpened():
    raise RuntimeError("Cannot open stereo video files!")

# ==========================================
# INITIALIZE MODULES
# ==========================================

rectifier = StereoRectifier(
    CALIBRATION_PATH
)

stereo = StereoDisparity(
    rectifier.Q
)

# ==========================================
# MEASUREMENT STATE
# ==========================================

state = {
    "mode": None,
    "points": [],
    "xyz": None,
    "disparity": None,
    "results": {},
    "paused": False
}

labels = {
    "h": "Person Height",
    "l": "Object Length",
    "w": "Object Width",
    "v": "Object Height"
}


# ==========================================
# MOUSE CALLBACK
# ==========================================

def mouse_callback(event, x, y, flags, param):

    if event != cv2.EVENT_LBUTTONDOWN:
        return

    if state["mode"] is None:
        return

    xyz = state["xyz"]
    disparity = state["disparity"]

    if xyz is None or disparity is None:
        return

    point_3d = get_3d_point(
        xyz,
        disparity,
        x,
        y
    )

    if point_3d is None:
        print("Invalid depth at selected point!")
        return

    state["points"].append(
        (x, y, point_3d)
    )

    print("Selected point:", (x, y))

    if len(state["points"]) == 2:

        p1 = state["points"][0][2]
        p2 = state["points"][1][2]

        distance = measure_distance(p1, p2)

        if distance is not None and np.isfinite(distance):

            label = labels[state["mode"]]

            state["results"][state["mode"]] = distance

            logger.save(
                measurement=state["mode"],
                distance=distance,
                point1=state["points"][0][:2],
                point2=state["points"][1][:2]
            )

            print(f"{label}: {distance:.2f} cm")

        state["points"] = []


# ==========================================
# WINDOW SETUP
# ==========================================

cv2.namedWindow("Left Rectified")
cv2.setMouseCallback(
    "Left Rectified",
    mouse_callback
)

cv2.namedWindow("Right Rectified")
cv2.namedWindow("Disparity")


# ==========================================
# FPS
# ==========================================

previous_time = time.perf_counter()
fps = 0

# Latest frames
left_rect = None
right_rect = None
disparity_color = None

print("\nStereo Measurement System")
print("-------------------------")
print("H : Person height")
print("L : Object length")
print("W : Object width")
print("V : Object height")
print("P : Pause / Resume")
print("C : Clear measurements")
print("Q : Exit")


# ==========================================
# MAIN LOOP
# ==========================================

while True:

    if not state["paused"]:

        ret_left, left_frame = left_cap.read()
        ret_right, right_frame = right_cap.read()

        if not ret_left or not ret_right:
            print("Video ended or frame unavailable.")
            break

        # ----------------------------------
        # RECTIFICATION
        # ----------------------------------

        left_rect, right_rect = rectifier.rectify(
            left_frame,
            right_frame
        )

        # ----------------------------------
        # DISPARITY
        # ----------------------------------

        disparity, disparity_color, xyz = stereo.compute(
            left_rect,
            right_rect
        )

        state["xyz"] = xyz
        state["disparity"] = disparity

        # ----------------------------------
        # FPS
        # ----------------------------------

        current_time = time.perf_counter()
        elapsed = current_time - previous_time

        if elapsed > 0:
            instant_fps = 1.0 / elapsed
            fps = 0.9 * fps + 0.1 * instant_fps if fps else instant_fps

        previous_time = current_time

    # ======================================
    # DISPLAY
    # ======================================

    display_left = left_rect.copy()

    # Draw selected measurement points
    for x, y, point in state["points"]:

        cv2.circle(
            display_left,
            (x, y),
            5,
            (0, 0, 255),
            -1
        )

    # Display measurement results
    y_text = 65

    for key, value in state["results"].items():

        text = f"{labels[key]}: {value:.1f} cm"

        cv2.putText(
            display_left,
            text,
            (10, y_text),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0),
            2
        )

        y_text += 25

    # Display active measurement mode
    mode_text = (
        labels[state["mode"]]
        if state["mode"] else "Select measurement mode"
    )

    cv2.putText(
        display_left,
        mode_text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 255),
        2
    )

    cv2.putText(
        display_left,
        f"FPS: {fps:.1f}",
        (500, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

    # Display video windows
    cv2.imshow("Left Rectified", display_left)
    cv2.imshow("Right Rectified", right_rect)
    cv2.imshow("Disparity", disparity_color)

    # ======================================
    # KEYBOARD INPUT
    # ======================================

    key = cv2.waitKey(30 if state["paused"] else 1) & 0xFF

    if key == ord('q'):
        break

    elif key == ord('p'):

        state["paused"] = not state["paused"]

        # Discard incomplete point selection
        state["points"] = []

        print("Paused" if state["paused"] else "Resumed")

    elif key in [ord('h'), ord('l'), ord('w'), ord('v')]:

        state["mode"] = chr(key)
        state["points"] = []

        print("Selected:", labels[state["mode"]])
        print("Click two measurement endpoints.")

    elif key == ord('c'):

        state["results"].clear()
        state["points"] = []

        print("Measurements cleared.")


# ==========================================
# CLEANUP
# ==========================================

left_cap.release()
right_cap.release()

cv2.destroyAllWindows()

print("\nFinal measurements:")

for key, value in state["results"].items():
    print(f"{labels[key]}: {value:.2f} cm")

print("Program stopped.")