# Step 1 - Main program

# 1. Open the camera and show the unmirrored live image.
# 2. Crop the center ROI and show its gray version.
# 3. Quit with q, Esc, or by closing either window.

import cv2

from step1_camera import crop_roi, open_camera, read_frame, to_gray

CAMERA_WINDOW = "GestureMusic - Camera"
ROI_WINDOW = "GestureMusic - ROI Gray"


def window_closed(window_name):
    return cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1


def main():
    camera = open_camera()

    while True:
        frame = read_frame(camera)

        if frame is None:
            print("Frame could not be read.")
            break

        roi = crop_roi(frame)
        gray = to_gray(roi)

        cv2.imshow(CAMERA_WINDOW, frame)
        cv2.imshow(ROI_WINDOW, gray)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord("q")):
            break

        if window_closed(CAMERA_WINDOW) or window_closed(ROI_WINDOW):
            break

    camera.release()
    cv2.destroyAllWindows()


main()
