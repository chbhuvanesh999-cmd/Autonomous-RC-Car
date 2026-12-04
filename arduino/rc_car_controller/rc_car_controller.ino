/*
  Safe starter firmware for three HC-SR04 sensors.
  Pin mapping from the project notes:
    Front TRIG D6, ECHO D7
    Left  TRIG D8, ECHO D9
    Right TRIG D10, ECHO D11

  IMPORTANT:
  - Relay outputs are intentionally NOT configured or activated.
  - This sketch only reports distances over USB serial at 115200 baud.
  - Confirm wiring and power before connecting sensors.
*/
const byte FRONT_TRIG = 6;
const byte FRONT_ECHO = 7;
const byte LEFT_TRIG  = 8;
const byte LEFT_ECHO  = 9;
const byte RIGHT_TRIG = 10;
const byte RIGHT_ECHO = 11;

float readDistanceCm(byte trigPin, byte echoPin) {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(3);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  unsigned long duration = pulseIn(echoPin, HIGH, 30000UL);
  if (duration == 0) return -1.0;
  return duration * 0.0343f / 2.0f;
}

void setup() {
  Serial.begin(115200);
  pinMode(FRONT_TRIG, OUTPUT);
  pinMode(FRONT_ECHO, INPUT);
  pinMode(LEFT_TRIG, OUTPUT);
  pinMode(LEFT_ECHO, INPUT);
  pinMode(RIGHT_TRIG, OUTPUT);
  pinMode(RIGHT_ECHO, INPUT);
  digitalWrite(FRONT_TRIG, LOW);
  digitalWrite(LEFT_TRIG, LOW);
  digitalWrite(RIGHT_TRIG, LOW);
}

void loop() {
  float front = readDistanceCm(FRONT_TRIG, FRONT_ECHO);
  delay(35);
  float left = readDistanceCm(LEFT_TRIG, LEFT_ECHO);
  delay(35);
  float right = readDistanceCm(RIGHT_TRIG, RIGHT_ECHO);

  bool safe = front > 20 && left > 20 && right > 20;
  if (front < 0 || left < 0 || right < 0) safe = false;

  Serial.print("D,");
  Serial.print(front, 0);
  Serial.print(",");
  Serial.print(left, 0);
  Serial.print(",");
  Serial.print(right, 0);
  Serial.print(",");
  Serial.println(safe ? "SAFE" : "STOP");

  delay(100);
}