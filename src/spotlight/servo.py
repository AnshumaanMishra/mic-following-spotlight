"""Servo control over Raspberry Pi GPIO, with a logging mock for other machines."""
import logging
import time

from . import config

log = logging.getLogger(__name__)

try:
    import RPi.GPIO as GPIO
except ImportError:  # not on a Raspberry Pi
    GPIO = None


class Servo:
    """Continuous-rotation servo driven by timed PWM pulses."""

    def __init__(self, pin: int = config.SERVO_PIN):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(pin, GPIO.OUT)
        self._pwm = GPIO.PWM(pin, config.PWM_FREQ_HZ)
        self._pwm.start(0)

    def set_angle(self, angle: float) -> None:
        """Rotate in the direction of `angle`'s sign for a time proportional to its size."""
        self._pwm.ChangeDutyCycle(12 if angle < 0 else 2)
        time.sleep(config.SECONDS_PER_90_DEG / 90 * abs(angle))
        self._pwm.ChangeDutyCycle(0)  # stop signal to reduce jitter

    def close(self) -> None:
        self._pwm.stop()
        GPIO.cleanup()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class MockServo:
    """Drop-in replacement that only logs, for development without hardware."""

    def set_angle(self, angle: float) -> None:
        log.info("[mock servo] angle=%.1f", angle)

    def close(self) -> None:
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def create_servo():
    """Return a real Servo on a Pi, otherwise a MockServo."""
    if GPIO is None:
        log.warning("RPi.GPIO not available; using mock servo")
        return MockServo()
    return Servo()
