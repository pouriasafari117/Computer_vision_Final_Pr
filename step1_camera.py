# Step 1 - Camera capture

# 1. Open the laptop camera and request YUYV at 640x480 and 30 FPS.
# 2. Check the real format and size, and fall back to MJPG only if YUYV fails.
# 3. Expose simple helpers so main.py can open the camera and read frames.

import cv2

WIDTH = 640
HEIGHT = 480
FPS = 30
MIN_FPS = 25


def open_camera(camera_index=0):
    camera = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

    if not camera.isOpened():
        camera.release()
        raise RuntimeError("Camera could not be opened.")

    chosen_format = "YUYV"
    use_format(camera, chosen_format)
    width, height, fps = actual_camera_values(camera)

    if width != WIDTH or height != HEIGHT or fps < MIN_FPS:
        print("YUYV did not reach 640x480@30. Trying MJPG...")
        chosen_format = "MJPG"
        use_format(camera, chosen_format)
        width, height, fps = actual_camera_values(camera)

    print("Camera ready:", chosen_format, width, "x", height, "at", round(fps, 1), "FPS")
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
    return frame
