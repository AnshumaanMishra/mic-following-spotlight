# Mic-Following Spotlight

Uses YOLO to detect the speaker and a PID loop to steer a servo-mounted spotlight (tracked as a red laser dot) toward them. Runs on a Raspberry Pi; on other machines a mock servo just logs the angles.

## Layout
```
src/spotlight/
  config.py   all tunable constants (camera, PID gains, servo, thresholds)
  pid.py      PID controller
  servo.py    GPIO servo driver + mock fallback
  vision.py   red-dot and person detection helpers
  main.py     entry point
tools/servo_test.py   interactive servo check
yolo-Weights/         YOLOv8n weights
```

## Hardware
| Part  | Pin (BOARD) | Notes             |
|-------|-------------|-------------------|
| Servo | 11          | 50 Hz PWM signal  |

## Setup
With [devenv](https://devenv.sh): `devenv shell` (or `direnv allow`) creates the venv and installs requirements; then use `track` and `servo-test`. Without Nix:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
python tools/servo_test.py                      # check the servo (needs PYTHONPATH=src)
cd src && python -m spotlight.main --camera /dev/video2
```
Press `q` in the preview window to quit. Tune `DEGREES_PER_PIXEL`, `DEADBAND_PX` and `MAX_STEP_DEG` in `config.py` for your rig.

## Progress
- [x] Speaker detection
- [x] Laser dot simulation and PID control
- [x] Distance calibration from detected height
- [x] Dot follows the speaker
- [x] Modular code
- [x] PID drives the servo (needs on-hardware calibration)
