# Hardware connections

## Arduino Uno to 4-channel relay module

| Arduino pin | Relay input | RC remote button |
|---|---|---|
| D2 | IN1 | Forward |
| D3 | IN2 | Reverse |
| D4 | IN3 | Right |
| D5 | IN4 | Left |

For each remote button, connect one relay channel's **COM** and **NO** across
the two contacts of that button switch. Leave NC unused. Confirm the switch
pads with power disconnected and verify continuity before connecting.

The firmware defaults to **active-LOW** relay inputs. If the actual module is
active-HIGH, change `RELAY_ACTIVE_LOW` in the Arduino sketch before powering
the relay board. Never assume the trigger polarity from appearance alone.

## Emergency stop

Connect an emergency-stop pushbutton's **normally-closed (NC)** contact between
Arduino D12 and GND. The circuit must be closed for movement to be permitted.
Pressing the button or disconnecting its wire opens the circuit and disables
all relay outputs. Do not omit this switch.

## HC-SR04 sensors to Arduino Uno

| Sensor | TRIG | ECHO |
|---|---:|---:|
| Front | D6 | D7 |
| Left | D8 | D9 |
| Right | D10 | D11 |

Power sensors from a suitable regulated 5 V supply and share logic ground with
the Arduino. Keep motor/relay supply wiring separate from logic supply wiring
as appropriate for the module. Do not power the RC motors from the Arduino 5 V
pin.

## Command and safety behaviour
- Raspberry Pi sends serial commands at 115200 baud: `M,FORWARD,300`,
  `M,LEFT,220`, `M,RIGHT,220`, `M,REVERSE,180`, or `M,STOP,0`.
- Arduino limits each movement pulse and has a 450 ms command watchdog.
- Forward is inhibited unless the front sensor has a valid reading above 30 cm.
- Left/right turns are inhibited unless the corresponding side sensor has a
  valid reading above 25 cm.
- Reverse is limited to a short pulse because there is no rear sensor.
- D12 emergency stop overrides all movement commands.

## Mandatory commissioning checklist
1. Keep the RC car raised so its wheels cannot touch the floor.
2. Disconnect the relay screw terminals from the RC remote at first.
3. Power the Arduino and verify all relay LEDs remain OFF at startup.
4. Test the D12 emergency-stop circuit and confirm it prevents relay activation.
5. Confirm relay polarity and each channel's mapping with a meter before
   connecting remote button contacts.
6. Connect one remote button at a time and verify direction with wheels raised.
7. Provide a physical way to remove motor power immediately.
8. Only perform low-speed tests in a clear, enclosed area with a spotter.

This pin map is the project's chosen wiring standard. It does not prove that
your particular relay module or remote has the same polarity/contact layout.
