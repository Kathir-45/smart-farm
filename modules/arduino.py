import serial
import json
import threading
import time

class ArduinoReader:
    def __init__(self, port=None, baud=115200):
        self.port = port
        self.baud = baud
        self.serial = None
        self.connected = False
        self.running = False
        self.thread = None
        
    def start(self):
        """Start Arduino connection"""
        if not self.port:
            print('⚠ No SERIAL_PORT configured. Using simulator.')
            return
        
        try:
            self.serial = serial.Serial(self.port, self.baud, timeout=1)
            self.connected = True
            print(f'✓ Reading Arduino data from {self.port} @ {self.baud} baud')
        except Exception as e:
            print(f'SerialPort error: {e}')
            self.connected = False
    
    def read_data(self, callback):
        """Read data from Arduino"""
        if not self.connected or not self.serial:
            return
        
        try:
            if self.serial.in_waiting > 0:
                line = self.serial.readline().decode('utf-8').strip()
                if line:
                    # Skip non-JSON lines (like "Arduino DHT Test Ready")
                    if not line.startswith('{'):
                        print(f'Arduino: {line}')
                        return
                    
                    try:
                        data = json.loads(line)
                        
                        # Skip error messages
                        if 'error' in data:
                            print(f'Arduino error: {data["error"]}')
                            return
                        
                        # Validate required fields
                        required = ['temperatureC', 'humidityPct', 'moisturePct', 'gasPpm']
                        if all(k in data for k in required):
                            payload = {
                                'timestamp': data.get('timestamp', int(time.time() * 1000)),
                                'temperatureC': float(data['temperatureC']),
                                'humidityPct': float(data['humidityPct']),
                                'moisturePct': float(data['moisturePct']),
                                'gasPpm': float(data['gasPpm'])
                            }
                            callback(payload)
                            print(f'✓ Arduino data: T={payload["temperatureC"]}°C H={payload["humidityPct"]}%')
                    except json.JSONDecodeError:
                        print(f'Invalid JSON from Arduino: {line}')
        except Exception as e:
            print(f'Arduino read error: {e}')
            print(f'Arduino read error: {e}')
    
    def write_pump(self, state):
        """Send pump command to Arduino"""
        if not self.connected or not self.serial:
            return
        
        try:
            cmd = json.dumps({'cmd': 'pump', 'state': 1 if state else 0})
            self.serial.write((cmd + '\n').encode('utf-8'))
        except Exception as e:
            print(f'Arduino write error: {e}')
    
    def is_connected(self):
        """Check if Arduino is connected"""
        return self.connected
    
    def stop(self):
        """Stop Arduino connection"""
        self.running = False
        if self.serial:
            self.serial.close()
        self.connected = False
