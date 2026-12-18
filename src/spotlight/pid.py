"""PID controller operating on numpy vectors."""
import numpy as np


class PID:
    def __init__(self, kp: float, ki: float, kd: float, rate: float):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.dt = 1 / rate
        self.reset()

    def reset(self) -> None:
        self.integral = 0
        self.prev_error = 0

    def update(self, setpoint: np.ndarray, current: np.ndarray) -> np.ndarray:
        """Return the control output moving `current` towards `setpoint`."""
        error = setpoint - current
        self.integral = self.integral + error * self.dt
        derivative = (error - self.prev_error) / self.dt
        self.prev_error = error
        return self.kp * error + self.ki * self.integral + self.kd * derivative
