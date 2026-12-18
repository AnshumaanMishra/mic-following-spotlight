"""Frame analysis: red laser-dot detection and person box helpers."""
import cv2
import numpy as np

NO_CIRCLE = np.array([[0, 0, 0]])
RED_LOW = np.array([20, 150, 150])
RED_HIGH = np.array([190, 255, 255])


def detect_red_dot(frame: np.ndarray) -> np.ndarray:
    """Return detected circles as [[x, y, r], ...], or [[0, 0, 0]] if none."""
    bgr = cv2.medianBlur(cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR), 3)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2Lab)
    mask = cv2.GaussianBlur(cv2.inRange(lab, RED_LOW, RED_HIGH), (5, 5), 2, 2)
    circles = cv2.HoughCircles(
        mask, cv2.HOUGH_GRADIENT, 1, mask.shape[0] / 8,
        param1=100, param2=18, minRadius=5, maxRadius=60,
    )
    if circles is None:
        return NO_CIRCLE
    return np.round(circles[0]).astype(int)


def box_corners_and_area(box, start_factor: float, end_factor: float):
    x1, y1, x2, y2 = box.xyxy[0]
    corners = np.array([
        [int(x1 * start_factor), int(y1 * start_factor)],
        [int(x2 * end_factor), int(y2 * end_factor)],
    ])
    return corners, abs(x2 - x1) * abs(y2 - y1)


def box_center(corners: np.ndarray) -> np.ndarray:
    return (corners[0] + corners[1]) // 2


def largest_person(boxes, start_factor=1.5, end_factor=0.9):
    """Return corners of the largest class-0 (person) box, or None."""
    best, best_area = None, 0
    for box in boxes:
        if int(box.cls[0]) != 0:
            continue
        corners, area = box_corners_and_area(box, start_factor, end_factor)
        if area >= best_area:
            best, best_area = corners, area
    return best


def draw_overlay(img, corners, circle) -> None:
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.rectangle(img, corners[0], corners[1], (255, 0, 255), 3)
    cv2.putText(img, str(box_center(corners)), tuple(int(v) for v in corners[0]), font, 1, (255, 0, 0), 2)
    x, y, r = (int(v) for v in circle)
    cv2.circle(img, (x, y), r, (0, 255, 0), 2)
    cv2.putText(img, f"[{x} {y}]", (x, y), font, 1, (255, 0, 0), 2)
