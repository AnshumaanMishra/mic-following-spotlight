"""Track the speaker with YOLO and steer the laser dot onto them with a PID loop."""
import cv2
import numpy as np
import pygame
from ultralytics import YOLO

from pid import PID
from servo import Servo
from vision import detect_red_dot, box_center, draw_overlay, largest_person

CAMERA_PATH = "/dev/video2"
MODEL_PATH = "yolo-Weights/yolov8n.pt"
FPS = 5
KP, KI, KD = 15e-2, 42e-3, 15e-1


def main() -> None:
    cap = cv2.VideoCapture(CAMERA_PATH)
    cap.set(3, 640)
    cap.set(4, 480)
    model = YOLO(MODEL_PATH)
    servo = Servo()
    pid = PID(KP, KI, KD, FPS)
    clock = pygame.time.Clock()

    try:
        while True:
            clock.tick(FPS)
            ok, img = cap.read()
            if not ok:
                break
            circles = detect_red_dot(img)
            light = circles[0, :2].copy()

            for result in model(img, stream=True):
                person = largest_person(result.boxes)
                if person is None:
                    continue
                if circles.any():
                    light = light + np.int64(pid.update(box_center(person), light))
                draw_overlay(img, person, circles[0])

            cv2.imshow("Webcam", img)
            if cv2.waitKey(1) == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        servo.close()


if __name__ == "__main__":
    main()
