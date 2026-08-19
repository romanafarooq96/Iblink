// ============================================================
// iBLINK - IR SENSOR + LED + FAN RELAY
// ============================================================

const int IR_PIN = 9;
const int LED_PIN = 7;
const int RELAY_PIN = 8;

// Change this to LOW if your IR sensor detects a blink when
// its output becomes LOW.
const int BLINK_STATE = HIGH;


// ============================================================
// SETUP
// ============================================================

void setup() {

  Serial.begin(9600);

  pinMode(IR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(RELAY_PIN, OUTPUT);

  digitalWrite(LED_PIN, LOW);
  digitalWrite(RELAY_PIN, LOW);

  Serial.println("iBLINK READY");
  Serial.println("IR SENSOR: D9");
  Serial.println("LED: D7");
  Serial.println("RELAY/FAN: D8");
}


// ============================================================
// LOOP
// ============================================================

void loop() {

  // ----------------------------------------------------------
  // 1. CHECK IR SENSOR
  // ----------------------------------------------------------

  int sensorValue = digitalRead(IR_PIN);

  if (sensorValue == BLINK_STATE) {

    unsigned long startTime = millis();

    // Wait until blink ends
    while (
      digitalRead(IR_PIN) == BLINK_STATE
    ) {

      delay(1);
    }

    unsigned long endTime = millis();

    unsigned long duration =
      endTime - startTime;


    // --------------------------------------------------------
    // SEND BLINK TO PYTHON
    // --------------------------------------------------------

    Serial.print("BLINK_DURATION:");
    Serial.println(duration);


    // Small delay to prevent duplicate detection
    delay(100);
  }


  // ----------------------------------------------------------
  // 2. CHECK COMMANDS FROM PYTHON
  // ----------------------------------------------------------

  if (Serial.available() > 0) {

    String command =
      Serial.readStringUntil('\n');

    command.trim();


    if (command == "LED_ON") {

      digitalWrite(LED_PIN, HIGH);

      Serial.println("LED_ON_OK");
    }


    else if (command == "LED_OFF") {

      digitalWrite(LED_PIN, LOW);

      Serial.println("LED_OFF_OK");
    }


    else if (command == "FAN_ON") {

      digitalWrite(RELAY_PIN, HIGH);

      Serial.println("FAN_ON_OK");
    }


    else if (command == "FAN_OFF") {

      digitalWrite(RELAY_PIN, LOW);

      Serial.println("FAN_OFF_OK");
    }
  }
}