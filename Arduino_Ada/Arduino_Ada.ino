void setup() {
  pinMode(2, INPUT_PULLUP);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  bool presionado = digitalRead(2) == LOW;
  digitalWrite(LED_BUILTIN, presionado ? HIGH : LOW);
}
