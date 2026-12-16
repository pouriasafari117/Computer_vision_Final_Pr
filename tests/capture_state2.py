# Capture second test state

# 1. Open the camera preview with clear on-screen instructions.
# 2. Wait for S to save one frame, or Q to cancel.
# 3. Save the captured frame for the segmentation comparison test.

import cv2

from step1_camera import open_camera, read_frame

PREVIEW_WINDOW = "State 2 capture"
OUTPUT_PATH = "docs/state2_capture.png"


def main():
    camera = open_camera()
    captured = None

    while True:
        frame = read_frame(camera)

        if frame is None:
            break

        preview = frame.copy()
        cv2.putText(preview, "Hand ONLY on plain wall. No face/body.",
                    (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        cv2.putText(preview, "One finger to the RIGHT. Press S to capture, Q to quit.",
                    (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 0, 0), 2)
        cv2.imshow(PREVIEW_WINDOW, preview)

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord("q")):
            break
        if key == ord("s"):
            captured = frame
            break
        if cv2.getWindowProperty(PREVIEW_WINDOW, cv2.WND_PROP_VISIBLE) < 1:
            break

    camera.release()
    cv2.destroyWindow(PREVIEW_WINDOW)

    if captured is None:
        print("No frame captured for state 2.")
        return

    cv2.imwrite(OUTPUT_PATH, captured)
    print("Saved:", OUTPUT_PATH)


main()
