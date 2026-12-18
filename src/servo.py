"""Servo control over Raspberry Pi GPIO."""
import time

import RPi.GPIO as GPIO

SERVO_PIN = 11
PWM_FREQ_HZ = 50
SECONDS_PER_90_DEG = 0.37


class Servo:
    def __init__(self, pin: int = SERVO_PIN):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(pin, GPIO.OUT)
        self._pwm = GPIO.PWM(pin, PWM_FREQ_HZ)
        self._pwm.start(0)

    def set_angle(self, angle: float) -> None:
        """Drive the (continuous) servo in one direction for a time proportional to angle."""
        duty = 12 if angle < 0 else 2
        self._pwm.ChangeDutyCycle(duty)
        time.sleep(SECONDS_PER_90_DEG / 90 * abs(angle))
        self._pwm.ChangeDutyCycle(0)  # stop signal to reduce jitter

    def close(self) -> None:
        self._pwm.stop()
        GPIO.cleanup()
