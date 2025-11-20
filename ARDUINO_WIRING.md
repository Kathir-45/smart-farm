# Arduino DHT Sensor Wiring Guide
## For Flask Smart Farm Dashboard

### 🔌 Components Required:
- Arduino Uno/Nano/Mega
- DHT11 or DHT22 Temperature & Humidity Sensor
- Pump Relay Module (optional - for testing pump control)
- Jumper wires
- USB cable (Arduino to PC)

---

## 📍 DHT11/DHT22 Sensor Connections

### DHT11 (3-pin module):
```
DHT11 Module        →    Arduino
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VCC  (+)            →    5V
DATA (OUT/S)        →    Pin 2
GND  (-)            →    GND
```

### DHT22 (4-pin sensor):
```
DHT22 Sensor        →    Arduino
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Pin 1 (VCC)         →    5V or 3.3V
Pin 2 (DATA)        →    Pin 2 (+ 10kΩ pullup resistor to VCC)
Pin 3 (NULL)        →    Not connected
Pin 4 (GND)         →    GND
```

**Note:** Most DHT11 modules have built-in pullup resistor. DHT22 raw sensor needs external 10kΩ resistor between DATA and VCC.

---

## 🔌 Optional: Pump Relay Module

```
Relay Module        →    Arduino
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
VCC                 →    5V
GND                 →    GND
IN (Signal)         →    Pin 8

Relay Output        →    External Circuit
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COM                 →    Pump Power Supply (+)
NO (Normally Open)  →    Pump Motor (+)
Pump Motor (-)      →    Power Supply (-)
```

⚠️ **IMPORTANT:** The relay switches external power (5V-12V DC) for the pump. Do NOT connect pump directly to Arduino!

---

## 🖥️ USB Connection

```
Arduino USB Port    →    PC COM Port
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
USB Type B/Micro    →    COM3 (check Device Manager)
```

---

## 📊 Complete Wiring Diagram

```
                    ┌─────────────────┐
                    │   Arduino Uno   │
                    │                 │
     DHT11/DHT22    │                 │
    ┌────────┐      │                 │
    │  VCC   ├──────┤ 5V              │
    │  DATA  ├──────┤ Pin 2           │
    │  GND   ├──────┤ GND             │
    └────────┘      │                 │
                    │                 │
    Relay Module    │                 │
    ┌────────┐      │                 │
    │  VCC   ├──────┤ 5V              │
    │  GND   ├──────┤ GND             │
    │  IN    ├──────┤ Pin 8           │
    └────────┘      │                 │
                    │                 │
                    │  USB Port       │─── USB Cable ──> PC (COM3)
                    │                 │
                    └─────────────────┘
```

---

## ✅ Testing Steps:

### 1. **Hardware Setup:**
   - Connect DHT sensor to Arduino (VCC → 5V, DATA → Pin 2, GND → GND)
   - Optionally connect relay module to Pin 8
   - Connect Arduino to PC via USB cable

### 2. **Identify COM Port:**
   - Windows: Device Manager → Ports (COM & LPT) → Find Arduino (e.g., COM3)
   - Update `.env` file if different from COM3

### 3. **Upload Arduino Code:**
   - Open `arduino_dht_test.ino` in Arduino IDE
   - Select Board: Tools → Board → Arduino Uno (or your model)
   - Select Port: Tools → Port → COM3
   - Click Upload (→) button

### 4. **Verify Serial Output:**
   - Open Serial Monitor (Ctrl+Shift+M)
   - Set baud rate to **115200**
   - You should see JSON output every 2 seconds:
   ```json
   {"timestamp":12345,"temperatureC":25.5,"humidityPct":60.0,"moisturePct":35.2,"gasPpm":420}
   ```

### 5. **Connect to Flask Dashboard:**
   - Close Serial Monitor (important!)
   - Start Flask server: `python app.py`
   - Open browser: http://localhost:5000
   - Toggle to **📡 Real-time** mode
   - You should see live DHT sensor data!

---

## 🔧 Troubleshooting:

| Problem | Solution |
|---------|----------|
| "Failed to read DHT sensor" | Check wiring, ensure sensor has power, wait 2 seconds after power-on |
| No serial output | Check baud rate is 115200, verify USB connection |
| Flask shows demo data | Close Arduino Serial Monitor, ensure COM3 is correct in `.env` |
| Pump doesn't work | Relay needs external power supply for pump motor |

---

## 📝 Pin Summary:

| Component | Arduino Pin |
|-----------|-------------|
| DHT Sensor Data | Pin 2 (Digital) |
| Pump Relay Signal | Pin 8 (Digital) |
| DHT Power | 5V |
| DHT Ground | GND |
| Relay Power | 5V |
| Relay Ground | GND |

---

## 💡 Tips:

- DHT11 works with 3.3V or 5V
- DHT22 is more accurate but slower (2-second minimum reading interval)
- Keep sensor away from heat sources for accurate readings
- Use shielded cable for DHT if wire length > 20cm
- Relay module LED indicates when pump is ON

