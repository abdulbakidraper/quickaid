// QuickAid Emergency - Fixed Version
// Buttons: 2,3,4 | Buzzer: 8
// Fixed buzzer functionality for button presses

const int btn1 = 2;
const int btn2 = 3;
const int btn3 = 4;
const int buzzer = 8;

unsigned long buzzerEnd = 0;
bool buzzing = false;
unsigned long lastButtonPress = 0;
const unsigned long debounceDelay = 300; // ms

bool adminDisabled = false; // Flag for admin disable

void setup() {
  Serial.begin(9600);
  
  pinMode(btn1, INPUT_PULLUP);
  pinMode(btn2, INPUT_PULLUP);
  pinMode(btn3, INPUT_PULLUP);
  pinMode(buzzer, OUTPUT);
  
  // Ensure buzzer is off initially
  digitalWrite(buzzer, LOW);
  noTone(buzzer);
  
  Serial.println("ARDUINO_READY");
}

void loop() {
  // Check for BUZZ/NOBUZZ command from Python
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    
    if (cmd.startsWith("EMERGENCY")) {
      if (adminDisabled) {
        Serial.println("EMERGENCY_BLOCKED_ADMIN_DISABLED");
      } else {
        Serial.println("BUZZ_ACK"); // Acknowledge command
        // Parse duration (default 3000ms)
        int firstColon = cmd.indexOf(':');
        if (firstColon > 0) {
          String durationStr = cmd.substring(firstColon + 1);
          int secondColon = durationStr.indexOf(':');
          if (secondColon > 0) {
            durationStr = durationStr.substring(0, secondColon);
          }
          startBuzzer(durationStr.toInt());
        } else {
          startBuzzer(3000); // default 3 seconds
        }
      }
    } else if (cmd == "NOBUZZ" || cmd == "STOP") {
      Serial.println("NOBUZZ_ACK"); // Acknowledge command
      stopBuzzer();
    } else if (cmd == "DISABLE") {
      Serial.println("DISABLE_ACK"); // Acknowledge disable command
      adminDisabled = true;
      buzzing = false;
      buzzerEnd = 0;
      digitalWrite(buzzer, LOW);
      noTone(buzzer);
      Serial.println("BUZZER_FORCE_STOPPED");
    } else if (cmd == "ENABLE") {
      Serial.println("ENABLE_ACK"); // Acknowledge enable command
      adminDisabled = false;
    }
  }
  
  // Handle button presses (with debouncing) - only if not admin disabled
  if (!adminDisabled) {
    unsigned long currentTime = millis();
    
    if (currentTime - lastButtonPress > debounceDelay) {
      if (digitalRead(btn1) == LOW) {
        sendEmergency("ROOM1");
        lastButtonPress = currentTime;
      } else if (digitalRead(btn2) == LOW) {
        sendEmergency("ROOM2");
        lastButtonPress = currentTime;
      } else if (digitalRead(btn3) == LOW) {
        sendEmergency("ROOM3");
        lastButtonPress = currentTime;
      }
    }
  }
  
  // Handle buzzer timing - stop immediately if admin disabled
  if (buzzing) {
    if (adminDisabled || millis() >= buzzerEnd) {
      stopBuzzer();
    } else {
      // Active buzzer pattern - simple on/off
      // For passive buzzer, use tone()
      if ((millis() / 200) % 2 == 0) {
        digitalWrite(buzzer, HIGH);
      } else {
        digitalWrite(buzzer, LOW);
      }
    }
  }
  
  delay(10); // Small delay for stability
}

void sendEmergency(const char* room) {
  // Don't send if admin disabled
  if (adminDisabled) {
    return;
  }
  
  Serial.println(room);  // Send ROOM1, ROOM2, or ROOM3 to Python
  Serial.print("[ARDUINO] Waiting for response from Python...");
  
  // Wait for Python response (up to 500ms)
  bool shouldBuzz = false;
  unsigned long startTime = millis();
  
  while (millis() - startTime < 500) {
    if (Serial.available()) {
      String response = Serial.readStringUntil('\n');
      response.trim();
      Serial.print("[ARDUINO] Received: ");
      Serial.println(response);
      
      if (response.startsWith("EMERGENCY")) {
        shouldBuzz = true;
        Serial.println("BUZZ_ACK");
        break;
      } else if (response == "NOBUZZ" || response == "STOP") {
        shouldBuzz = false;
        Serial.println("NOBUZZ_ACK");
        break;
      }
    }
  }
  
  // If shouldBuzz is true AND not admin disabled, start buzzing
  if (shouldBuzz && !adminDisabled) {
    Serial.println("[ARDUINO] Buzzer ON");
    startBuzzer(3000); // Buzz for 3 seconds
  } else {
    Serial.println("[ARDUINO] Buzzer OFF (no buzz or admin disabled)");
  }
  
  // Wait for button release with timeout
  unsigned long releaseTimeout = millis() + 1000;
  while ((digitalRead(btn1) == LOW || digitalRead(btn2) == LOW || digitalRead(btn3) == LOW) 
         && millis() < releaseTimeout) {
    delay(10);
  }
}

void startBuzzer(unsigned long duration) {
  // Block buzzer if admin disabled
  if (adminDisabled) {
    Serial.println("BUZZER_BLOCKED_ADMIN_DISABLED");
    return;
  }
  buzzing = true;
  buzzerEnd = millis() + duration;
  digitalWrite(buzzer, HIGH); // For active buzzer
  // tone(buzzer, 1500); // Uncomment for passive buzzer
  Serial.println("BUZZER_STARTED");
}

void stopBuzzer() {
  buzzing = false;
  digitalWrite(buzzer, LOW); // For active buzzer
  noTone(buzzer); // For passive buzzer
  Serial.println("BUZZER_STOPPED");
}
