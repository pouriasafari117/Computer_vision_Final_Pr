# Step 1 - Main program

# 1. Open the camera and show the unmirrored live image.
# 2. Resize every frame to 160x120, stretch light, and threshold it.
# 3. Quit with q, Esc, or by closing any window.

import cv2

from step1_camera import open_camera, read_frame, resize_frame, to_gray
from step2_threshold import gamma_correct, histogram_stretch, make_binary

CAMERA_WINDOW = "GestureMusic - Camera"
GRAY_WINDOW = "GestureMusic - Stretched Gray"
BINARY_WINDOW = "GestureMusic - Binary"


def window_closed(window_name):
    return cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1


def main():
    camera = open_camera()

    while True:
        frame = read_frame(camera)

        if frame is None:
            print("Frame could not be read.")
            break

        small = resize_frame(frame)
        gray = to_gray(small)
        stretched = histogram_stretch(gray)
        corrected = gamma_correct(stretched)
        binary, threshold = make_binary(corrected)

        binary_view = binary.copy()
        cv2.putText(binary_view, "T=" + str(threshold), (4, 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35, 255, 1)

        cv2.imshow(CAMERA_WINDOW, frame)
        cv2.imshow(GRAY_WINDOW, corrected)
        cv2.imshow(BINARY_WINDOW, binary_view)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord("q")):
            break

        if (window_closed(CAMERA_WINDOW) or
                window_closed(GRAY_WINDOW) or
                window_closed(BINARY_WINDOW)):
            break

    camera.release()
    cv2.destroyAllWindows()


main()
