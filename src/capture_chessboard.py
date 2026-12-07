import os
import time
import cv2

# =========================
# CONFIGURATION
# =========================

CAMERA_LEFT_ID = 1
CAMERA_RIGHT_ID = 2

IMAGE_WIDTH = 640
IMAGE_HEIGHT = 480

CHESSBOARD_SIZE = (9, 6)  # Inner corners
CAPTURE_INTERVAL = 5.0   # Interval waktu simpan otomatis (detik)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LEFT_DIR = os.path.join(BASE_DIR, "calibration_images", "left")
RIGHT_DIR = os.path.join(BASE_DIR, "calibration_images", "right")

os.makedirs(LEFT_DIR, exist_ok=True)
os.makedirs(RIGHT_DIR, exist_ok=True)


# =========================
# INITIALIZE CAMERAS
# =========================

left_cam = cv2.VideoCapture(CAMERA_LEFT_ID)
right_cam = cv2.VideoCapture(CAMERA_RIGHT_ID)

for cam in [left_cam, right_cam]:
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, IMAGE_WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, IMAGE_HEIGHT)

if not left_cam.isOpened() or not right_cam.isOpened():
    raise RuntimeError(
        "Tidak dapat membuka kedua kamera. Periksa koneksi dan camera ID."
    )

print("Kamera berhasil dibuka.")
print(f"Auto-capture aktif setiap {CAPTURE_INTERVAL:.0f} detik (saat chessboard terdeteksi di kedua kamera).")
print("Tekan Q untuk keluar.")


# =========================
# CAPTURE LOOP
# =========================

image_count = len([
    name for name in os.listdir(LEFT_DIR)
    if name.endswith(".jpg")
])

last_capture_time = time.monotonic()

while True:

    # Grab kedua frame terlebih dahulu untuk mengurangi
    # selisih waktu pengambilan gambar.
    left_grabbed = left_cam.grab()
    right_grabbed = right_cam.grab()

    if not left_grabbed or not right_grabbed:
        print("Gagal mengambil frame.")
        break

    ret_left, left_frame = left_cam.retrieve()
    ret_right, right_frame = right_cam.retrieve()

    if not ret_left or not ret_right:
        break

    # Detect chessboard
    gray_left = cv2.cvtColor(left_frame, cv2.COLOR_BGR2GRAY)
    gray_right = cv2.cvtColor(right_frame, cv2.COLOR_BGR2GRAY)

    found_left, corners_left = cv2.findChessboardCorners(
        gray_left, CHESSBOARD_SIZE
    )

    found_right, corners_right = cv2.findChessboardCorners(
        gray_right, CHESSBOARD_SIZE
    )

    # Draw detected corners
    display_left = left_frame.copy()
    display_right = right_frame.copy()

    if found_left:
        cv2.drawChessboardCorners(
            display_left, CHESSBOARD_SIZE, corners_left, found_left
        )

    if found_right:
        cv2.drawChessboardCorners(
            display_right, CHESSBOARD_SIZE, corners_right, found_right
        )

    now = time.monotonic()
    elapsed = now - last_capture_time
    remaining = max(0.0, CAPTURE_INTERVAL - elapsed)

    # Simpan otomatis tiap 10 detik jika chessboard terdeteksi di kedua kamera
    if elapsed >= CAPTURE_INTERVAL:
        if found_left and found_right:
            filename = f"pair_{image_count:03d}.jpg"

            left_path = os.path.join(LEFT_DIR, filename)
            right_path = os.path.join(RIGHT_DIR, filename)

            cv2.imwrite(left_path, left_frame)
            cv2.imwrite(right_path, right_frame)

            print(f"Saved: {filename}")
            image_count += 1
            last_capture_time = now
        else:
            print("Menunggu chessboard terdeteksi di kedua kamera untuk menyimpan...")

    # Tampilkan sisa waktu hitung mundur di jendela kamera kiri
    status_text = (
        f"Next capture: {remaining:.1f}s"
        if (found_left and found_right)
        else "Chessboard not found in both cams"
    )
    cv2.putText(
        display_left,
        status_text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        2,
        (0, 255, 0) if (found_left and found_right) else (0, 0, 255),
        2
    )

    cv2.imshow("Left Camera", display_left)
    cv2.imshow("Right Camera", display_right)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break


# =========================
# CLEANUP
# =========================

left_cam.release()
right_cam.release()

cv2.destroyAllWindows()

print(f"\nTotal pasangan gambar: {image_count}")