#include <WiFi.h>
#include <FirebaseESP32.h>

#define RXD2 4
#define TXD2 -1  // not used

// Replace with your network credentials
#define WIFI_SSID "iPhone"
#define WIFI_PASSWORD "A@980900"

// Replace with your Firebase project info
#define FIREBASE_HOST "soil-monitoring-system-baed7-default-rtdb.asia-southeast1.firebasedatabase.app"
#define FIREBASE_AUTH "8GKjMvjF5magL0m3k41f161tRi1pcsXaGHzWqDIi"

// Firebase and Serial2
FirebaseData firebaseData;

void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, RXD2, TXD2);

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500); Serial.print(".");
  }
  Serial.println("\n✅ WiFi Connected");

  Firebase.begin(FIREBASE_HOST, FIREBASE_AUTH);
  Firebase.reconnectWiFi(true);

  Serial.println("🟢 ESP32 Ready to receive and upload");
}

void loop() {
  if (Serial2.available()) {
    String data = Serial2.readStringUntil('\n');
    Serial.println("📥 Received: " + data);

    // Parse values
    float temp = getValue(data, "TEMP=").toFloat();
    float hum = getValue(data, "HUM=").toFloat();
    int rain = getValue(data, "RAINFALL=").toInt();
    float ph = getValue(data, "PH=").toFloat();

    // ⛔ Skip upload if temp and humidity are both 0 (invalid)
    if (temp == 0 && hum == 0) {
      Serial.println("⚠️ Skipped sending due to invalid sensor values (temp & humidity are 0)\n");
      return;
    }

    // ✅ Send to Firebase
    Firebase.setFloat(firebaseData, "SoilData/temperature", temp);
    Firebase.setFloat(firebaseData, "SoilData/humidity", hum);
    Firebase.setFloat(firebaseData, "SoilData/pH", ph);
    Firebase.setInt(firebaseData, "SoilData/rain", rain);

    if (rain == 1) {
      Firebase.setString(firebaseData, "/rain_status", "Rain Detected");
    } else {
      Firebase.setString(firebaseData, "/rain_status", "No Rain");
    }

    Serial.println("✅ Data sent to Firebase\n");
  }
}

// Helper function to extract values from string
String getValue(String data, String key) {
  int startIndex = data.indexOf(key);
  if (startIndex == -1) return "";
  startIndex += key.length();
  int endIndex = data.indexOf(",", startIndex);
  if (endIndex == -1) endIndex = data.length();
  return data.substring(startIndex, endIndex);
}
