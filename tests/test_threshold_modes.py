# Test - White background threshold modes

# 1. Show the camera preview and wait for the user to press S.
# 2. Apply Otsu thresholding in dark-subject and light-subject modes.
# 3. Save the original frame and a three-panel comparison image.

import cv2
import numpy as np

from step1_camera import open_camera, read_frame, resize_frame, to_gray
from step2_threshold import histogram_stretch, make_binary

PREVIEW_WINDOW = "Put hand on WHITE background - press S to capture, Q to quit"
OUTPUT_PATH = "docs/step2_white_bg_test.png"
ORIGINAL_PATH = "docs/white_bg_capture.png"


def label(image, text):
    view = image.copy()
    cv2.putText(view, text, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 1)
    return view


def main():
    camera = open_camera()
    captured = None

    while True:
        frame = read_frame(camera)

        if frame is None:
            break

        preview = frame.copy()
        cv2.putText(preview, "White background + one hand. Press S to capture.",
                    (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        cv2.imshow(PREVIEW_WINDOW, preview)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord("q")):
            break
        if key == ord("s"):
            captured = frame
            break

    camera.release()
    cv2.destroyWindow(PREVIEW_WINDOW)

    if captured is None:
        print("No frame captured.")
        return

    gray = to_gray(resize_frame(captured))
    stretched = histogram_stretch(gray)
    binary, threshold = make_binary(stretched)
    inverted = 255 - binary

    cv2.imwrite(ORIGINAL_PATH, captured)

    size = (480, 360)
    panel_original = label(cv2.resize(captured, size), "Original")
    panel_dark = label(cv2.cvtColor(cv2.resize(binary, size, interpolation=cv2.INTER_NEAREST),
                                    cv2.COLOR_GRAY2BGR), "Subject black (normal)")
    panel_light = label(cv2.cvtColor(cv2.resize(inverted, size, interpolation=cv2.INTER_NEAREST),
                                     cv2.COLOR_GRAY2BGR), "Subject white (inverted)")

    comparison = np.hstack([panel_original, panel_dark, panel_light])
    cv2.imwrite(OUTPUT_PATH, comparison)
    print("Captured. Threshold:", threshold)
    print("Saved:", OUTPUT_PATH)


main()
