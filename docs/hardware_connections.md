# Hardware connections (project notes; verify before wiring)

## HC-SR04 sensors to Arduino Uno
| Sensor | TRIG | ECHO |
|---|---:|---:|
| Front | D6 | D7 |
| Left | D8 | D9 |
| Right | D10 | D11 |

All sensors need appropriate VCC and GND connections. HC-SR04 ECHO is typically
5 V; use a suitable level shifter or voltage divider if connecting to a 3.3 V
input. The Arduino Uno uses 5 V logic.

## Relay module notes
The earlier project pin plan was:
- IN1: Arduino D2 — Forward
- IN2: Arduino D3 — Reverse
- IN3: Arduino D4 — Right
- IN4: Arduino D5 — Left

For each isolated remote button switch, COM and NO are typically wired across
the two switch contacts; NC is left unused. Confirm the relay terminal labels
on the actual module and verify the remote's switch pads with power removed.
This document is not a substitute for checking the actual board.

## Safety
Do not connect remote battery rails to relay contacts. Do not activate the
relays until relay logic, contact mapping, independent power, and an emergency
stop have been verified. Keep wheels lifted for initial tests.