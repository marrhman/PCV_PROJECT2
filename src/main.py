
import cv2
import time
import os

from rectification import StereoRectifier


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CALIBRATION_PATH = os.path.join(
    BASE_DIR,
    "calibration",
    "stereo_calibration.yaml"
)

CAMERA_INDEX = 0

# Follow calibration resolution: 640 x 480
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# ==========================================
# CAMERA INPUT
# ==========================================

# Temporary: use laptop webcam
cap = cv2.VideoCapture(CAMERA_INDEX)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

if not cap.isOpened():
    raise RuntimeError("Cannot open laptop webcam!")

# ==========================================
# INITIALIZE RECTIFICATION
# ==========================================

rectifier = StereoRectifier(CALIBRATION_PATH)

print("Stereo Rectification Started")
print(f"Resolution: {FRAME_WIDTH} x {FRAME_HEIGHT}")
print("Press Q to exit")

# FPS calculation
previous_time = time.perf_counter()
fps = 0

# ==========================================
# MAIN LOOP
# ==========================================

while True:

    ret, frame = cap.read()

    if not ret:
        print("Failed to capture frame")
        break

    # --------------------------------------
    # TEMPORARY STEREO INPUT
    # --------------------------------------

    # Duplicate laptop webcam frame.
    # Left and right currently use the same image.

    left_frame = frame.copy()
    right_frame = frame.copy()

    # --------------------------------------
    # RECTIFICATION
    # --------------------------------------

    left_rect, right_rect = rectifier.rectify(
        left_frame,
        right_frame
    )

    # --------------------------------------
    # VISUALIZATION
    # --------------------------------------

    # Draw horizontal reference lines
    for y in range(0, FRAME_HEIGHT, 40):

        cv2.line(
            left_rect,
            (0, y),
            (FRAME_WIDTH, y),
            (0, 255, 0),
            1
        )

        cv2.line(
            right_rect,
            (0, y),
            (FRAME_WIDTH, y),
            (0, 255, 0),
            1
        )

    # Calculate FPS
    current_time = time.perf_counter()
    elapsed = current_time - previous_time

    if elapsed > 0:
        fps = 1 / elapsed

    previous_time = current_time

    # Display FPS
    cv2.putText(
        left_rect,
        f"FPS: {fps:.1f}",
        (15, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    # Combine left and right images
    combined = cv2.hconcat([
        left_rect,
        right_rect
    ])

    cv2.imshow(
        "Stereo Rectification - Left | Right",
        combined
    )

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


# ==========================================
# CLEANUP
# ==========================================

cap.release()
cv2.destroyAllWindows()

print("Program stopped.")
