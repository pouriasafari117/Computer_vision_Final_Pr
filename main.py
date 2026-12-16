# Step 1 - Main program

# 1. Open the camera through step1_camera.
# 2. Read frames in a loop and show the live image.
# 3. Quit with q or Esc and release the camera safely.

import cv2

from step1_camera import open_camera, read_frame


def main():
    camera = open_camera()

    try:
        while True:
            frame = read_frame(camera)

            if frame is None:
                print("Frame could not be read.")
                break

            cv2.imshow("GestureMusic - Step 1", frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q")):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
