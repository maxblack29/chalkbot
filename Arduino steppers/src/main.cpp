#include <Arduino.h>
#include <AccelStepper.h>

constexpr int ENABLE_PIN = 8;
constexpr int Z_STEP_PIN = 4;
constexpr int Z_DIR_PIN  = 7;

AccelStepper stepperZ(AccelStepper::DRIVER, Z_STEP_PIN, Z_DIR_PIN);

void setup() {
  // Enable the stepper drivers on the CNC shield (Active LOW)
  pinMode(ENABLE_PIN, OUTPUT);
  digitalWrite(ENABLE_PIN, LOW);

  stepperZ.setMaxSpeed(1000.0);
  stepperZ.setAcceleration(500.0);
  stepperZ.moveTo(1600);
}

void loop() {
  if (stepperZ.distanceToGo() == 0) {
    stepperZ.moveTo(-stepperZ.currentPosition());
  }
  stepperZ.run();
}
