/*
 * Arduino DHT Sensor Test Code for Flask Dashboard
 * Reads DHT11/DHT22 sensor and sends JSON data via Serial
 * Moisture and Gas values are simulated for testing
 */

#include <DHT.h>
#include <ArduinoJson.h>

// DHT Sensor Configuration
#define DHTPIN 2          // DHT sensor connected to pin 2
#define DHTTYPE DHT11     // Change to DHT22 if using DHT22 sensor

DHT dht(DHTPIN, DHTTYPE);

// Pump Control
#define PUMP_PIN 8        // Pump relay connected to pin 8

void setup() {
  Serial.begin(115200);
  dht.begin();
  pinMode(PUMP_PIN, OUTPUT);
  digitalWrite(PUMP_PIN, LOW);
  
  delay(2000); // Wait for sensor to stabilize
  Serial.println("Arduino DHT Test Ready");
}

void loop() {
  // Read DHT sensor
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();
  
  // Check if reading failed
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("{\"error\": \"Failed to read DHT sensor\"}");
    delay(2000);
    return;
  }
  
  // Create JSON document
  StaticJsonDocument<200> doc;
  doc["timestamp"] = millis();
  doc["temperatureC"] = round(temperature * 10) / 10.0;
  doc["humidityPct"] = round(humidity * 10) / 10.0;
  doc["moisturePct"] = -1;  // Not connected
  doc["gasPpm"] = -1;        // Not connected
  
  // Send JSON to Serial
  serializeJson(doc, Serial);
  Serial.println();
  
  // Check for incoming commands from Flask
  if (Serial.available() > 0) {
    String command = Serial.readStringUntil('\n');
    handleCommand(command);
  }
  
  delay(2000); // Send data every 2 seconds
}

void handleCommand(String cmd) {
  StaticJsonDocument<100> doc;
  DeserializationError error = deserializeJson(doc, cmd);
  
  if (error) {
    return;
  }
  
  // Handle pump control
  if (doc["cmd"] == "pump") {
    int state = doc["state"];
    digitalWrite(PUMP_PIN, state ? HIGH : LOW);
    Serial.print("{\"pump\": ");
    Serial.print(state);
    Serial.println("}");
  }
}
