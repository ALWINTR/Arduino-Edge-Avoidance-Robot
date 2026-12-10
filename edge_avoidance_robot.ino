// =============================================================
// Autonomous 2WD Edge Avoidance Robot with Dual HC-SR04
// =============================================================

// --- Ultrasonic Pins ---
const int LEFT_TRIG_PIN  = 9;
const int LEFT_ECHO_PIN  = 8;
const int RIGHT_TRIG_PIN = 7;
const int RIGHT_ECHO_PIN = 6;

// --- L298N Motor Driver Pins ---
const int ENA = 10;  // Left Motor Speed (PWM)
const int IN1 = 12;  // Left Motor Direction (swapped with IN2)
const int IN2 = 11;

const int IN3 = 3;   // Right Motor Direction (swapped with IN4)
const int IN4 = 4;
const int ENB = 5;   // Right Motor Speed (PWM)

// --- Navigation & Threshold Settings ---
// Lowered threshold for earlier detection (normal table is ~5-7cm)
const float EDGE_THRESHOLD_CM = 9.5;

// Motor speeds (0 - 255)
const int CRUISE_SPEED  = 65;  // Slow forward crawl
const int TURN_SPEED    = 85;  // Clean pivot speed
const int REVERSE_SPEED = 90;  // Strong, prompt reverse to pull away from the cliff immediately!

// Pulse timeout in microseconds (prevents blocking)
const unsigned long TIMEOUT_US = 15000;

void setup() {
  Serial.begin(9600); // Standard Arduino Serial Monitor baud rate

  // Ultrasonic sensor pins
  pinMode(LEFT_TRIG_PIN, OUTPUT);
  pinMode(LEFT_ECHO_PIN, INPUT);
  pinMode(RIGHT_TRIG_PIN, OUTPUT);
  pinMode(RIGHT_ECHO_PIN, INPUT);

  // Motor pins
  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENB, OUTPUT);

  stopMotors();
  delay(1000); // Startup grace period
  Serial.println("=========================================");
  Serial.println(" Edge Avoidance Robot Online (9600 Baud) ");
  Serial.println("=========================================");
}

// ----------------- Sensor Function -----------------
float getDistance(int trigPin, int echoPin) {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  unsigned long duration = pulseIn(echoPin, HIGH, TIMEOUT_US);
  if (duration == 0) return 999.0; // Echo timeout = edge/cliff
  return duration * 0.01715;
}

// ----------------- Motor Primitives -----------------
void setMotorSpeed(int leftSpeed, int rightSpeed) {
  analogWrite(ENA, constrain(leftSpeed, 0, 255));
  analogWrite(ENB, constrain(rightSpeed, 0, 255));
}

void forward() {
  setMotorSpeed(CRUISE_SPEED, CRUISE_SPEED);
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void reverse() {
  setMotorSpeed(REVERSE_SPEED, REVERSE_SPEED);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void turnLeft() {
  setMotorSpeed(TURN_SPEED, TURN_SPEED);
  // Left backward, Right forward (spin turn)
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void turnRight() {
  setMotorSpeed(TURN_SPEED, TURN_SPEED);
  // Left forward, Right backward (spin turn)
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void stopMotors() {
  setMotorSpeed(0, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

// ----------------- Main Control Loop -----------------
void loop() {
  // Read left sensor
  float leftDist = getDistance(LEFT_TRIG_PIN, LEFT_ECHO_PIN);
  delay(10); // Dissipate acoustic echo

  // Read right sensor
  float rightDist = getDistance(RIGHT_TRIG_PIN, RIGHT_ECHO_PIN);

  bool leftEdge     = (leftDist > EDGE_THRESHOLD_CM);
  bool rightEdge    = (rightDist > EDGE_THRESHOLD_CM);
  bool edgeDetected = (leftEdge || rightEdge);

  // --- Continuous Telemetry Stream (Every 200ms) ---
  static unsigned long lastPrintTime = 0;
  if (millis() - lastPrintTime >= 200) {
    lastPrintTime = millis();
    Serial.print("L: ");
    if (leftDist >= 900.0) Serial.print("EDGE");
    else { Serial.print(leftDist, 1); Serial.print("cm"); }

    Serial.print("  |  R: ");
    if (rightDist >= 900.0) Serial.print("EDGE");
    else { Serial.print(rightDist, 1); Serial.print("cm"); }

    Serial.print("  ->  Action: ");
    if (leftEdge && rightEdge) Serial.println("[CLIFF - BACK & TURN]");
    else if (leftEdge) Serial.println("[LEFT EDGE - PIVOT RIGHT]");
    else if (rightEdge) Serial.println("[RIGHT EDGE - PIVOT LEFT]");
    else Serial.println("[DRIVING FORWARD]");
  }

  // --- Directional Edge Avoidance (Left, Right & Cliff) ---
  if (leftEdge && rightEdge) {
    // Cliff ahead on both sides: Emergency Stop -> Deep Reverse -> Spin Turn
    stopMotors();
    delay(50);
    reverse();
    delay(700); // Back far away from the drop
    stopMotors();
    delay(100);
    turnRight();
    delay(600); // Spin 180 degrees
    stopMotors();
    delay(100);
  } 
  else if (leftEdge) {
    // Left edge detected: Emergency Stop -> Back up well onto safe table -> Turn Right
    stopMotors();
    delay(50);
    reverse();
    delay(600); // Back up far enough so left wheel is safely back
    stopMotors();
    delay(100);
    turnRight();
    delay(450); // Pivot right away from the edge
    stopMotors();
    delay(100);
  } 
  else if (rightEdge) {
    // Right edge detected: Emergency Stop -> Back up well onto safe table -> Turn Left
    stopMotors();
    delay(50);
    reverse();
    delay(600); // Back up far enough so right wheel is safely back
    stopMotors();
    delay(100);
    turnLeft();
    delay(450); // Pivot left away from the edge
    stopMotors();
    delay(100);
  } 
  else {
    // Floor is safe: Drive forward
    forward();
  }

  delay(20);
}
