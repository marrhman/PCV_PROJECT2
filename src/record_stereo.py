import cv2
import os
import time

# =========================
# CONFIGURATION
# =========================

CAMERA_LEFT_ID = 1
CAMERA_RIGHT_ID = 2

WIDTH = 640
HEIGHT = 480
FPS = 30

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO_DIR = os.path.join(BASE_DIR, "videos")

LEFT_OUTPUT = os.path.join(VIDEO_DIR, "left.mp4")
RIGHT_OUTPUT = os.path.join(VIDEO_DIR, "right.mp4")

os.makedirs(VIDEO_DIR, exist_ok=True)


# =========================
# INITIALIZE CAMERAS
# =========================

left_cam = cv2.VideoCapture(CAMERA_LEFT_ID, cv2.CAP_DSHOW)
right_cam = cv2.VideoCapture(CAMERA_RIGHT_ID, cv2.CAP_DSHOW)

for cam in [left_cam, right_cam]:
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
    cam.set(cv2.CAP_PROP_FPS, FPS)

if not left_cam.isOpened() or not right_cam.isOpened():
    raise RuntimeError("Gagal membuka kedua webcam.")

# Read initial frames to verify resolution
left_cam.grab()
right_cam.grab()

ret_left, left_frame = left_cam.retrieve()
ret_right, right_frame = right_cam.retrieve()

if not ret_left or not ret_right:
    raise RuntimeError("Gagal membaca frame dari webcam.")

if left_frame.shape[:2] != (HEIGHT, WIDTH):
    raise RuntimeError(f"Resolusi kamera kiri tidak sesuai: {left_frame.shape[1]}x{left_frame.shape[0]}")

if right_frame.shape[:2] != (HEIGHT, WIDTH):
    raise RuntimeError(f"Resolusi kamera kanan tidak sesuai: {right_frame.shape[1]}x{right_frame.shape[0]}")


# =========================
# INITIALIZE VIDEO WRITERS
# =========================

fourcc = cv2.VideoWriter_fourcc(*"mp4v")

left_writer = cv2.VideoWriter(
    LEFT_OUTPUT, fourcc, FPS, (WIDTH, HEIGHT)
)

right_writer = cv2.VideoWriter(
    RIGHT_OUTPUT, fourcc, FPS, (WIDTH, HEIGHT)
)

if not left_writer.isOpened() or not right_writer.isOpened():
    raise RuntimeError("Gagal membuat file video.")


# =========================
# RECORDING LOOP
# =========================

frame_count = 0
start_time = time.perf_counter()

print("Stereo recording started.")
print("Press Q to stop recording.")

try:
    while True:

        # Grab both cameras before retrieving frames
        grabbed_left = left_cam.grab()
        grabbed_right = right_cam.grab()

        if not grabbed_left or not grabbed_right:
            print("Gagal mengambil frame.")
            break

        ret_left, left_frame = left_cam.retrieve()
        ret_right, right_frame = right_cam.retrieve()

        if not ret_left or not ret_right:
            print("Gagal membaca frame.")
            break

        # Save both frames
        left_writer.write(left_frame)
        right_writer.write(right_frame)

        frame_count += 1

        # Calculate recording FPS
        elapsed = time.perf_counter() - start_time
        recording_fps = frame_count / elapsed if elapsed > 0 else 0

        # Preview
        left_preview = left_frame.copy()
        right_preview = right_frame.copy()

        cv2.putText(
            left_preview,
            f"LEFT | FPS: {recording_fps:.1f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            right_preview,
            f"RIGHT | FPS: {recording_fps:.1f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.imshow("Left Webcam", left_preview)
        cv2.imshow("Right Webcam", right_preview)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    # =========================
    # CLEANUP
    # =========================

    left_cam.release()
    right_cam.release()

    left_writer.release()
    right_writer.release()

    cv2.destroyAllWindows()

    elapsed = time.perf_counter() - start_time

    print("\nRecording finished.")
    print(f"Total frames: {frame_count}")
    print(f"Duration: {elapsed:.2f} seconds")
    print(f"Average FPS: {frame_count / elapsed if elapsed > 0 else 0:.2f}")

    print(f"Left video: {LEFT_OUTPUT}")
    print(f"Right video: {RIGHT_OUTPUT}")