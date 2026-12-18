"""Track the speaker with YOLO and steer the spotlight onto them with a PID loop.

Run from the `src` directory:  python -m spotlight.main
"""
import argparse
import logging
import time

import cv2
import numpy as np
from ultralytics import YOLO

from . import config
from .pid import PID
from .servo import create_servo
from .vision import box_center, detect_red_dot, draw_overlay, largest_person

log = logging.getLogger("spotlight")


def pixel_error_to_angle(dx: float) -> float:
    """Map horizontal pixel correction to a clamped servo angle, ignoring small errors."""
    if abs(dx) < config.DEADBAND_PX:
        return 0.0
    return float(np.clip(dx * config.DEGREES_PER_PIXEL, -config.MAX_STEP_DEG, config.MAX_STEP_DEG))


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--camera", default=config.CAMERA_PATH, help="camera device path or index")
    p.add_argument("--model", default=config.MODEL_PATH, help="YOLO weights file")
    return p.parse_args()


def open_camera(source: str) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(int(source) if source.isdigit() else source)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    return cap


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    args = parse_args()
    cap = open_camera(args.camera)
    model = YOLO(args.model)
    pid = PID(config.KP, config.KI, config.KD, config.FPS)
    frame_time = 1 / config.FPS

    try:
        with create_servo() as servo:
            while True:
                started = time.monotonic()
                ok, img = cap.read()
                if not ok:
                    log.error("camera read failed")
                    break

                circles = detect_red_dot(img)
                dot = circles[0, :2]
                dot_found = bool(circles.any())

                for result in model(img, stream=True, verbose=False):
                    person = largest_person(result.boxes)
                    if person is None or not dot_found:
                        continue
                    correction = pid.update(box_center(person), dot)
                    angle = pixel_error_to_angle(correction[0])
                    log.info("dot=%s person=%s angle=%.1f", dot, box_center(person), angle)
                    if angle:
                        servo.set_angle(angle)
                    draw_overlay(img, person, circles[0])

                cv2.imshow("Webcam", img)
                if cv2.waitKey(1) == ord("q"):
                    break
                time.sleep(max(0.0, frame_time - (time.monotonic() - started)))
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
