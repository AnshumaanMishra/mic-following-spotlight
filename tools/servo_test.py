"""Interactive hardware check: enter an angle (negative reverses) to rotate the servo.

Run from the repo root:  PYTHONPATH=src python tools/servo_test.py
"""
from spotlight.servo import create_servo

with create_servo() as servo:
    try:
        while True:
            servo.set_angle(float(input("angle (ctrl-c to quit): ")))
    except (KeyboardInterrupt, EOFError):
        print()
