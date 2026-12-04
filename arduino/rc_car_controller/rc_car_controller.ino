/*
  Autonomous RC car controller - Arduino Uno.

  Relay mapping:
    D2 -> IN1 -> Forward
    D3 -> IN2 -> Reverse
    D4 -> IN3 -> Right
    D5 -> IN4 -> Left

  Ultrasonic mapping:
    Front TRIG D6 / ECHO D7
    Left  TRIG D8 / ECHO D9
    Right TRIG D10 / ECHO D11

  Emergency stop:
    D12 -> normally-closed (NC) switch -> GND.
    Closed circuit = ready; open circuit / pressed / disconnected = STOP.

  Serial protocol from Raspberry Pi:
    M,FORWARD,250
    M,REVERSE,180
    M,LEFT,220
    M,RIGHT,220
    M,STOP,0

  IMPORTANT: Most relay boards are active-LOW. If yours is active-HIGH,
  change RELAY_ACTIVE_LOW below. Test with the RC car wheels lifted.
*/
const byte RELAY_FORWARD = 2;
const byte RELAY_REVERSE = 3;
const byte RELAY_RIGHT = 4;
const byte RELAY_LEFT = 5;

const byte FRONT_TRIG = 6;
const byte FRONT_ECHO = 7;
const byte LEFT_TRIG  = 8;
const byte LEFT_ECHO  = 9;
const byte RIGHT_TRIG = 10;
const byte RIGHT_ECHO = 11;
const byte ESTOP_PIN  = 12;

const bool RELAY_ACTIVE_LOW = true;
const unsigned long COMMAND_WATCHDOG_MS = 450;
const float FRONT_MIN_CM = 30.0;
const float SIDE_MIN_CM = 25.0;

unsigned long motionStartedAt = 0;
unsigned long motionDurationMs = 0;
unsigned long lastCommandAt = 0;
unsigned long lastSensorReadAt = 0;
byte activeRelay = 0;

float frontCm = -1;
float leftCm = -1;
float rightCm = -1;

byte relayOnLevel()  { return RELAY_ACTIVE_LOW ? LOW : HIGH; }
byte relayOffLevel() { return RELAY_ACTIVE_LOW ? HIGH : LOW; }

void allRelaysOff() {
  digitalWrite(RELAY_FORWARD, relayOffLevel());
  digitalWrite(RELAY_REVERSE, relayOffLevel());
  digitalWrite(RELAY_RIGHT, relayOffLevel());
  digitalWrite(RELAY_LEFT, relayOffLevel());
  activeRelay = 0;
  motionDurationMs = 0;
}

bool estopReady() {
  return digitalRead(ESTOP_PIN) == LOW; // NC contact closed to GND
}

float readDistanceCm(byte trigPin, byte echoPin) {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(3);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  unsigned long duration = pulseIn(echoPin, HIGH, 15000UL);
  if (duration == 0) return -1.0;
  return duration * 0.0343f / 2.0f;
}

void updateSensors() {
  frontCm = readDistanceCm(FRONT_TRIG, FRONT_ECHO);
  delay(8);
  leftCm = readDistanceCm(LEFT_TRIG, LEFT_ECHO);
  delay(8);
  rightCm = readDistanceCm(RIGHT_TRIG, RIGHT_ECHO);
}

void startMotion(const String &direction, unsigned long requestedMs) {
  allRelaysOff();

  if (!estopReady()) return;
  if (requestedMs == 0) return;

  byte selectedRelay = 0;
  unsigned long maxDuration = 250;

  if (direction == "FORWARD") {
    if (frontCm < FRONT_MIN_CM) return;
    selectedRelay = RELAY_FORWARD;
    maxDuration = 300;
  } else if (direction == "REVERSE") {
    // There is no rear ultrasonic sensor; reverse is deliberately brief.
    selectedRelay = RELAY_REVERSE;
    maxDuration = 180;
  } else if (direction == "LEFT") {
    if (leftCm < SIDE_MIN_CM) return;
    selectedRelay = RELAY_LEFT;
    maxDuration = 220;
  } else if (direction == "RIGHT") {
    if (rightCm < SIDE_MIN_CM) return;
    selectedRelay = RELAY_RIGHT;
    maxDuration = 220;
  } else {
    return;
  }

  motionDurationMs = min(requestedMs, maxDuration);
  motionStartedAt = millis();
  lastCommandAt = millis();
  activeRelay = selectedRelay;
  digitalWrite(selectedRelay, relayOnLevel());
}

void processSerial() {
  if (!Serial.available()) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (!line.startsWith("M,")) return;

  int firstComma = line.indexOf(',');
  int secondComma = line.indexOf(',', firstComma + 1);
  if (secondComma < 0) return;

  String direction = line.substring(firstComma + 1, secondComma);
  unsigned long duration = (unsigned long) line.substring(secondComma + 1).toInt();

  if (direction == "STOP") {
    allRelaysOff();
    lastCommandAt = millis();
    return;
  }
  startMotion(direction, duration);
}

void setup() {
  // Set safe output levels before switching pins to OUTPUT.
  digitalWrite(RELAY_FORWARD, relayOffLevel());
  digitalWrite(RELAY_REVERSE, relayOffLevel());
  digitalWrite(RELAY_RIGHT, relayOffLevel());
  digitalWrite(RELAY_LEFT, relayOffLevel());
  pinMode(RELAY_FORWARD, OUTPUT);
  pinMode(RELAY_REVERSE, OUTPUT);
  pinMode(RELAY_RIGHT, OUTPUT);
  pinMode(RELAY_LEFT, OUTPUT);
  allRelaysOff();

  pinMode(FRONT_TRIG, OUTPUT);
  pinMode(FRONT_ECHO, INPUT);
  pinMode(LEFT_TRIG, OUTPUT);
  pinMode(LEFT_ECHO, INPUT);
  pinMode(RIGHT_TRIG, OUTPUT);
  pinMode(RIGHT_ECHO, INPUT);
  pinMode(ESTOP_PIN, INPUT_PULLUP);

  Serial.begin(115200);
  Serial.setTimeout(20);
  updateSensors();
  lastCommandAt = millis();
}

void loop() {
  processSerial();

  if (!estopReady()) {
    allRelaysOff();
  }

  unsigned long now = millis();

  if (activeRelay != 0 &&
      (now - motionStartedAt >= motionDurationMs ||
       now - lastCommandAt >= COMMAND_WATCHDOG_MS)) {
    allRelaysOff();
  }

  if (now - lastSensorReadAt >= 120) {
    updateSensors();
    lastSensorReadAt = millis();

    bool safe = estopReady() &&
                frontCm >= FRONT_MIN_CM &&
                leftCm >= SIDE_MIN_CM &&
                rightCm >= SIDE_MIN_CM;
    Serial.print("D,");
    Serial.print(frontCm, 0);
    Serial.print(",");
    Serial.print(leftCm, 0);
    Serial.print(",");
    Serial.print(rightCm, 0);
    Serial.print(",");
    Serial.println(safe ? "SAFE" : "STOP");
  }
}