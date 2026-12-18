"""Central configuration for the spotlight tracker."""

# Camera / model
CAMERA_PATH = "/dev/video2"
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
MODEL_PATH = "yolo-Weights/yolov8n.pt"
FPS = 5

# PID gains (applied to pixel error)
KP, KI, KD = 15e-2, 42e-3, 15e-1

# Servo (physical BOARD pin numbering)
SERVO_PIN = 11
PWM_FREQ_HZ = 50
SECONDS_PER_90_DEG = 0.37

# Pixel error -> servo angle
DEGREES_PER_PIXEL = 0.1
DEADBAND_PX = 15
MAX_STEP_DEG = 30

# Red dot detection (Lab colour range)
RED_LOW = (20, 150, 150)
RED_HIGH = (190, 255, 255)
