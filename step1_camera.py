# Step 1 - Camera capture, ROI, and gray image

# 1. Open the camera with YUYV at 640x480 and request 30 FPS.
# 2. Read each frame, undo the mirror effect, and crop the center ROI.
# 3. Convert the ROI to gray so later steps need less work.

import cv2

WIDTH = 640
HEIGHT = 480
FPS = 30  # requested rate; lower real FPS is acceptable

ROI_WIDTH = 320
ROI_HEIGHT = 320


def open_camera(camera_index=0):
    camera = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

    if not camera.isOpened():
        camera.release()
        raise RuntimeError("Camera could not be opened.")

    chosen_format = "YUYV"
    use_format(camera, chosen_format)
    width, height, fps = actual_camera_values(camera)

    if width != WIDTH or height != HEIGHT:
        print("YUYV did not give 640x480. Trying MJPG...")
        chosen_format = "MJPG"
        use_format(camera, chosen_format)
        width, height, fps = actual_camera_values(camera)

    print("Camera ready:", chosen_format, width, "x", height, "at", round(fps, 1), "FPS")
    print("Low FPS is fine: one still frame is enough for a sign.")
    return camera


def use_format(camera, format_name):
    fourcc = cv2.VideoWriter_fourcc(*format_name)
    camera.set(cv2.CAP_PROP_FOURCC, fourcc)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
    camera.set(cv2.CAP_PROP_FPS, FPS)
    camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)


def actual_camera_values(camera):
    width = int(camera.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = camera.get(cv2.CAP_PROP_FPS)
    return width, height, fps


def read_frame(camera):
    ok, frame = camera.read()

    if not ok:
        return None

    return cv2.flip(frame, 1)


def crop_roi(frame):
    height, width = frame.shape[:2]
    x = (width - ROI_WIDTH) // 2
    y = (height - ROI_HEIGHT) // 2
    return frame[y:y + ROI_HEIGHT, x:x + ROI_WIDTH]


def to_gray(frame):
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
