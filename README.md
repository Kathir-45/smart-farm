# Smart Farm Dashboard - Flask Version

Complete conversion of the React/Node.js dashboard to Flask + HTML/CSS/JavaScript.

## 🚀 Features

- ✅ Real-time sensor monitoring (Temperature, Humidity, Soil Moisture, Gas)
- ✅ Arduino integration via Serial Port
- ✅ WebSocket communication (Socket.IO)
- ✅ Interactive charts (Chart.js)
- ✅ Pump control & auto-watering
- ✅ Telegram bot notifications
- ✅ AI What-if Analysis (Gemini)
- ✅ Data export (JSON/CSV)
- ✅ Dark/Light mode
- ✅ Responsive design
- ✅ Demo mode with simulated data


## For any Help
[DM Me](https://wa.me/+918608793647?text=Hello)


## 📦 Installation

### 1. Create Virtual Environment

```bash
cd flask-app
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Edit `.env` file:
- Add your Telegram bot token
- Add your Gemini API key
- Configure serial port (if using Arduino)

### 5. Run the Application

```bash
python app.py
```

Visit: **http://localhost:5000**

## 🔧 Configuration

### Serial Port (Arduino)

If using Arduino, set in `.env`:
```env
SERIAL_PORT=COM3          # Windows
# SERIAL_PORT=/dev/ttyUSB0  # Linux
SERIAL_BAUD=115200
```

Leave empty to use demo mode with simulated data.

### Telegram Bot

1. Get bot token from @BotFather on Telegram
2. Add to `.env`:
```env
TELEGRAM_BOT_TOKEN=your_token_here
```

### Gemini AI

1. Get API key from https://makersuite.google.com/app/apikey
2. Add to `.env`:
```env
GEMINI_API_KEY=your_api_key_here
```

## 🎨 Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Flask + Flask-SocketIO |
| Frontend | HTML5 + CSS3 + Vanilla JavaScript |
| Real-time | Socket.IO |
| Charts | Chart.js |
| Database | Supabase (optional) |
| Hardware | PySerial (Arduino) |
| Notifications | python-telegram-bot |
| AI | Google Generative AI |

## 📁 Project Structure

```
flask-app/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── modules/
│   ├── arduino.py        # Serial communication
│   ├── telegram_bot.py   # Telegram integration
│   ├── gemini_ai.py      # AI analysis
│   ├── alerts.py         # Alert manager
│   └── database.py       # Supabase integration
├── templates/
│   └── index.html        # Main dashboard HTML
└── static/
    ├── css/
    │   └── style.css     # Styles
    └── js/
        └── main.js       # Client-side logic
```

## 🔄 Differences from React Version

| Feature | React Version | Flask Version |
|---------|--------------|---------------|
| Frontend Framework | React + TypeScript | Vanilla JavaScript |
| Build Tool | Vite | None (static files) |
| Styling | Tailwind CSS (compiled) | Custom CSS |
| Charts | Recharts | Chart.js |
| State Management | React hooks | Plain JavaScript |
| WebSocket | ws library | Socket.IO |
| Backend | Node.js + Express | Flask |
| Package Manager | npm | pip |

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard |
| `/api/status` | GET | Server status |
| `/api/telegram/status` | GET | Telegram bot status |
| `/api/whatif/analyze` | POST | AI question answering |
| `/api/whatif/predict` | POST | AI predictions |
| `/api/whatif/scenario` | POST | Scenario analysis |
| `/api/whatif/optimize` | GET | Get optimization plan |
| `/api/export` | POST | Export sensor data |

## 🔌 Socket.IO Events

| Event | Direction | Description |
|-------|-----------|-------------|
| `connect` | Client → Server | Connection established |
| `reading` | Server → Client | New sensor reading |
| `pump` | Server → Client | Pump state update |
| `automation` | Server → Client | Automation settings |
| `control` | Client → Server | Control commands |
| `alert` | Server → Client | New alert triggered |

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in .env
PORT=5001
```

### Serial Port Not Found
- Check COM port in Device Manager (Windows)
- Verify Arduino is connected
- Update `SERIAL_PORT` in `.env`

### Telegram Bot Not Working
- Verify token is correct
- Check bot is not blocked
- Ensure internet connection

### Gemini AI Errors
- Verify API key is valid
- Check quota/rate limits
- Ensure internet connection

## 📝 License

MIT License - Same as original project

## 🤝 Contributing

Same features as React version, different tech stack.

## 📧 Support

For issues specific to Flask version, check logs in terminal.


