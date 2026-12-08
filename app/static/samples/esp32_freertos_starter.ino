// ESP32 Starter Firmware with intentional blocking delay() & unsafe ISR (SWE-IOT-501)
const int LED_PIN = 2;
const int BTN_PIN = 4;

// BUG 1: Heavy Serial print inside Interrupt Service Routine crashes Watchdog!
void IRAM_ATTR onButtonISR() {
  Serial.println("Button pressed inside ISR!");
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BTN_PIN, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(BTN_PIN), onButtonISR, FALLING);
}

void loop() {
  // BUG 2: Blocking delay(5000) freezes button & MQTT response for 5 full seconds!
  digitalWrite(LED_PIN, HIGH);
  delay(5000);
  digitalWrite(LED_PIN, LOW);
  delay(5000);
}
