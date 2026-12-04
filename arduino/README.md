# Arduino firmware

`rc_car_controller.ino` is a safe starter sensor sketch, not the original
uploaded firmware from the user's previous machine. It reads three HC-SR04
sensors and emits `D,front,left,right,SAFE|STOP` at 115200 baud.

**Relay outputs are deliberately not configured or energized.** Verify your
actual wiring and sensor pinout before uploading. The sketch does not drive
the RC remote buttons or motors.