from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from dotenv import load_dotenv
import os
import json
import random
from datetime import datetime
from modules.arduino import ArduinoReader
from modules.telegram_bot import TelegramBot
from modules.gemini_ai import GeminiAI
from modules.alerts import AlertManager
from modules.database import Database

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
CORS(app)

# Initialize SocketIO
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize modules
arduino = ArduinoReader(
    port=os.getenv('SERIAL_PORT'),
    baud=int(os.getenv('SERIAL_BAUD', 115200))
)
telegram = TelegramBot(os.getenv('TELEGRAM_BOT_TOKEN'))
gemini = GeminiAI(os.getenv('GEMINI_API_KEY'))
alerts = AlertManager()
db = Database(
    url=os.getenv('SUPABASE_URL'),
    key=os.getenv('SUPABASE_ANON_KEY')
)

# Global state
state = {
    'temperatureC': 25.0,
    'humidityPct': 55.0,
    'moisturePct': 35.0,
    'gasPpm': 400.0
}
pump_state = False
automation = {'enabled': False, 'low': 30, 'high': 60}
data_store = []
current_mode = 'realtime'  # Default to 'realtime' mode

# Simulator for demo mode
def random_walk(prev, step, min_val, max_val):
    next_val = prev + (random.random() * 2 - 1) * step
    return max(min_val, min(max_val, round(next_val, 2)))

def simulate_data():
    """Generate simulated sensor data"""
    global state
    state['temperatureC'] = random_walk(state['temperatureC'], 0.4, 18, 32)
    state['humidityPct'] = random_walk(state['humidityPct'], 1.2, 30, 80)
    state['moisturePct'] = random_walk(state['moisturePct'], 1.0, 10, 60)
    state['gasPpm'] = random_walk(state['gasPpm'], 30, 200, 2000)
    
    payload = {
        'timestamp': int(datetime.now().timestamp() * 1000),
        **state,
        'deviceId': os.getenv('DEVICE_ID', 'node-1')
    }
    
    data_store.append(payload)
    if len(data_store) > 200:
        data_store.pop(0)
    
    socketio.emit('reading', payload)
    alerts.evaluate(payload)
    
    # Auto-watering
    if automation['enabled']:
        global pump_state
        if not pump_state and state['moisturePct'] < automation['low']:
            set_pump(True)
        elif pump_state and state['moisturePct'] >= automation['high']:
            set_pump(False)

def set_pump(on):
    """Control pump state"""
    global pump_state
    pump_state = bool(on)
    arduino.write_pump(pump_state)
    socketio.emit('pump', {'state': pump_state})
    db.update_pump_state(os.getenv('DEVICE_ID', 'node-1'), pump_state)

# Routes
@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    """API status endpoint"""
    return jsonify({
        'status': 'ok',
        'arduino': arduino.is_connected(),
        'telegram': telegram.is_active(),
        'gemini': gemini.is_configured()
    })

@app.route('/api/telegram/status')
def telegram_status():
    """Get Telegram bot status"""
    return jsonify({
        'subscribers': telegram.get_subscriber_count(),
        'botToken': 'configured' if telegram.is_active() else 'not configured'
    })

@app.route('/api/whatif/analyze', methods=['POST'])
def whatif_analyze():
    """AI question answering"""
    data = request.json
    question = data.get('question')
    if not question:
        return jsonify({'success': False, 'error': 'Question is required'}), 400
    
    result = gemini.analyze(data_store, question)
    return jsonify(result)

@app.route('/api/whatif/predict', methods=['POST'])
def whatif_predict():
    """AI predictions"""
    data = request.json
    metric = data.get('metric')
    hours_ahead = data.get('hoursAhead', 24)
    
    if not metric:
        return jsonify({'success': False, 'error': 'Metric is required'}), 400
    
    result = gemini.predict_future(data_store, metric, hours_ahead)
    return jsonify(result)

@app.route('/api/whatif/scenario', methods=['POST'])
def whatif_scenario():
    """AI scenario analysis"""
    data = request.json
    scenario = data.get('scenario')
    
    if not scenario:
        return jsonify({'success': False, 'error': 'Scenario is required'}), 400
    
    result = gemini.analyze_scenario(data_store, scenario)
    return jsonify(result)

@app.route('/api/whatif/optimize', methods=['GET'])
def whatif_optimize():
    """AI optimization recommendations"""
    result = gemini.get_optimization(data_store)
    return jsonify(result)

@app.route('/api/export', methods=['POST'])
def export_data():
    """Export sensor data"""
    data = request.json
    start = data.get('start')
    end = data.get('end')
    format_type = data.get('format', 'json')
    
    filtered_data = [
        d for d in data_store
        if (not start or d['timestamp'] >= start) and (not end or d['timestamp'] <= end)
    ]
    
    if format_type == 'csv':
        # Convert to CSV format
        csv_data = "timestamp,temperatureC,humidityPct,moisturePct,gasPpm\n"
        for row in filtered_data:
            csv_data += f"{row['timestamp']},{row['temperatureC']},{row['humidityPct']},{row['moisturePct']},{row['gasPpm']}\n"
        return csv_data, 200, {'Content-Type': 'text/csv'}
    
    return jsonify(filtered_data)

# SocketIO events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('hello', {'message': 'Connected to sensor stream'})
    emit('pump', {'state': pump_state})
    emit('automation', automation)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

@socketio.on('control')
def handle_control(data):
    """Handle control messages from client"""
    global automation, current_mode
    
    if 'pump' in data:
        set_pump(data['pump'])
    
    if 'automation' in data:
        automation.update(data['automation'])
        socketio.emit('automation', automation)
        db.update_automation(os.getenv('DEVICE_ID', 'node-1'), automation)
    
    if 'mode' in data:
        current_mode = data['mode']
        print(f"📡 Mode switched to: {current_mode}")

# Arduino data handler
def on_arduino_data(payload):
    """Callback for Arduino data"""
    global state
    state.update({
        'temperatureC': payload['temperatureC'],
        'humidityPct': payload['humidityPct'],
        'moisturePct': payload['moisturePct'],
        'gasPpm': payload['gasPpm']
    })
    
    data_store.append(payload)
    if len(data_store) > 200:
        data_store.pop(0)
    
    print(f'📤 Emitting reading to clients: T={payload["temperatureC"]}°C H={payload["humidityPct"]}%')
    
    # Emit to all connected clients on default namespace
    socketio.emit('reading', payload, namespace='/')
    
    alerts.evaluate(payload)
    # db.insert_reading(payload)  # Commented out to reduce load during testing
    
    # Auto-watering
    if automation['enabled']:
        global pump_state
        if not pump_state and state['moisturePct'] < automation['low']:
            set_pump(True)
        elif pump_state and state['moisturePct'] >= automation['high']:
            set_pump(False)

# Alert handlers
def on_alert(alert):
    """Handle new alert"""
    print(f"⚠️  ALERT: {alert['rule']['name']}")
    message = f"{alert['rule']['name']}\n{alert['rule']['metric']}: {alert['reading'][alert['rule']['metric']]}"
    telegram.send_alert(message, alert['reading'])
    socketio.emit('alert', alert)

def on_resolved(alert):
    """Handle resolved alert"""
    print(f"✅ RESOLVED: {alert['rule']['name']}")
    socketio.emit('alert_resolved', alert)

# Setup alert callbacks
alerts.on_alert = on_alert
alerts.on_resolved = on_resolved

# Background task for simulation
def background_task():
    """Background task for demo mode"""
    import time
    with app.app_context():
        while True:
            if current_mode == 'realtime' and arduino.is_connected():
                # Read from Arduino in real-time mode (check frequently)
                for _ in range(10):  # Check 10 times per cycle
                    arduino.read_data(on_arduino_data)
                    socketio.sleep(0.2)  # Use socketio.sleep instead of time.sleep
            elif current_mode == 'demo':
                # Use simulator in demo mode
                simulate_data()
                socketio.sleep(2)  # Demo updates every 2 seconds
            else:
                # If realtime mode but no Arduino, wait
                socketio.sleep(2)

if __name__ == '__main__':
    # Start Arduino reader
    arduino.start()
    
    # Start Telegram bot
    telegram.start()
    
    # Add default alert rules
    if os.getenv('ALERT_MOISTURE_LOW'):
        alerts.add_rule({
            'id': 'moisture_low',
            'name': 'Low Soil Moisture',
            'metric': 'moisturePct',
            'condition': 'below',
            'threshold': float(os.getenv('ALERT_MOISTURE_LOW')),
            'channels': ['telegram']
        })
    
    # Start background task using socketio
    socketio.start_background_task(background_task)
    
    # Run Flask app
    port = int(os.getenv('PORT', 5000))
    print(f'🚀 Flask server running on http://localhost:{port}')
    socketio.run(app, host='0.0.0.0', port=port, debug=True, allow_unsafe_werkzeug=True)
