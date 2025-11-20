import google.generativeai as genai
from datetime import datetime

class GeminiAI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.model = None
        self.configured = False
        
        if api_key and api_key != 'your_gemini_api_key_here':
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-2.0-flash')
                self.configured = True
                print('✓ Gemini AI initialized for What-if Analysis')
            except Exception as e:
                print(f'⚠ Gemini API error: {e}')
        else:
            print('⚠ Gemini API key not configured - What-if Analysis disabled')
    
    def analyze(self, data, question):
        """Analyze sensor data with question"""
        if not self.configured:
            return {'success': False, 'error': 'Gemini API not configured. Add GEMINI_API_KEY to .env file.'}
        
        try:
            summary = self._prepare_summary(data)
            
            prompt = f"""You are an agricultural AI assistant. Answer the question concisely using ONLY the data provided.

DATA: {summary}

QUESTION: {question}

RULES:
- Keep response under 200 words
- Use bullet points, not paragraphs
- Include ONLY relevant information
- Use emojis sparingly (max 3)
- Structure: Answer → Data → Action

FORMAT:
🎯 Answer: [Direct answer in 1-2 sentences]

📊 Key Data:
• [Relevant metric 1]
• [Relevant metric 2]
• [Relevant metric 3]

✅ Action:
• [Specific recommendation 1]
• [Specific recommendation 2]"""
            
            response = self.model.generate_content(prompt)
            
            return {
                'success': True,
                'analysis': response.text,
                'dataPoints': len(data),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def predict_future(self, data, metric, hours_ahead=24):
        """Predict future trends"""
        if not self.configured:
            return {'success': False, 'error': 'Gemini API not configured'}
        
        try:
            recent = data[-100:] if len(data) > 100 else data
            stats = self._calc_stats(recent, metric)
            trend = self._calc_trend(recent, metric)
            
            prompt = f"""Predict {metric} for next {hours_ahead} hours. Be CONCISE (max 150 words).

CURRENT: {stats.get('current', 'N/A')}
TREND: {trend.get('direction', 'N/A')} ({trend.get('percentChange', 'N/A')})
RANGE: {stats.get('min', 'N/A')} - {stats.get('max', 'N/A')}

FORMAT (use exactly this structure):
🔮 Prediction: [1 sentence trend forecast]

📈 Expected Values:
• Next 6h: [range]
• Next 12h: [range]
• Next 24h: [range]

⚠️ Alert: [1 sentence warning or "None"]

💡 Action: [1 specific recommendation]"""
            
            response = self.model.generate_content(prompt)
            
            return {
                'success': True,
                'prediction': response.text,
                'metric': metric,
                'hoursAhead': hours_ahead,
                'basedOnDataPoints': len(recent),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def analyze_scenario(self, data, scenario):
        """Analyze what-if scenario"""
        if not self.configured:
            return {'success': False, 'error': 'Gemini API not configured'}
        
        try:
            stats = self._calc_all_stats(data)
            
            prompt = f"""Analyze scenario impact. CONCISE response (max 180 words).

CURRENT: Temp {stats['temperature']['current']}°C, Moisture {stats['moisture']['current']}%
SCENARIO: {scenario}

FORMAT (exactly):
🧪 Impact Summary: [2 sentences on immediate effect]

📊 Expected Changes:
• Temperature: [change]
• Moisture: [change]
• Plant Health: [impact]

⚠️ Risk Level: [Low/Medium/High] - [why in 1 sentence]

✅ Recommendations:
• [Action 1]
• [Action 2]

⏱️ Timeline: [When effects appear]"""
            
            response = self.model.generate_content(prompt)
            
            return {
                'success': True,
                'analysis': response.text,
                'scenario': scenario,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_optimization(self, data):
        """Get optimization recommendations"""
        if not self.configured:
            return {'success': False, 'error': 'Gemini API not configured'}
        
        try:
            stats = self._calc_all_stats(data)
            trends = self._calc_all_trends(data)
            
            prompt = f"""Generate optimization plan. STRICT limit: 250 words max.

DATA: Temp {stats['temperature']['current']}°C ({trends['temperature']['direction']}), Moisture {stats['moisture']['current']}% ({trends['moisture']['direction']})

FORMAT (use EXACTLY this):
⚡ TOP 3 OPTIMIZATIONS

1️⃣ [Category Emoji + Name]
Priority: [High/Med/Low] | Impact: [High/Med/Low]
• Action: [Specific step]
• Result: [Expected outcome]
• Cost: [Low/Med/High]

2️⃣ [Category Emoji + Name]
Priority: [High/Med/Low] | Impact: [High/Med/Low]
• Action: [Specific step]
• Result: [Expected outcome]
• Cost: [Low/Med/High]

3️⃣ [Category Emoji + Name]
Priority: [High/Med/Low] | Impact: [High/Med/Low]
• Action: [Specific step]
• Result: [Expected outcome]
• Cost: [Low/Med/High]

Categories: 💧Water, 🌡️Temp, 🌱Soil, 💨Air, ⚡Energy"""
            
            response = self.model.generate_content(prompt)
            
            return {
                'success': True,
                'recommendations': response.text,
                'basedOnDataPoints': len(data),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def is_configured(self):
        """Check if AI is configured"""
        return self.configured
    
    # Helper methods
    def _prepare_summary(self, data):
        if not data:
            return 'No data available'
        
        recent = data[-50:] if len(data) > 50 else data
        stats = self._calc_all_stats(recent)
        trends = self._calc_all_trends(recent)
        
        return f"""Readings: {len(data)} | Latest: {datetime.fromtimestamp(data[-1]['timestamp']/1000).strftime('%Y-%m-%d %H:%M:%S')}
Temp: {stats['temperature']['current']}°C ({trends['temperature']['direction']})
Humidity: {stats['humidity']['current']}% ({trends['humidity']['direction']})
Moisture: {stats['moisture']['current']}% ({trends['moisture']['direction']})
Gas: {stats['gas']['current']}ppm ({trends['gas']['direction']})"""
    
    def _calc_stats(self, data, metric):
        values = [d.get(metric) for d in data if metric in d]
        if not values:
            return {}
        
        return {
            'current': round(values[-1], 2),
            'min': round(min(values), 2),
            'max': round(max(values), 2),
            'avg': round(sum(values) / len(values), 2)
        }
    
    def _calc_all_stats(self, data):
        return {
            'temperature': self._calc_stats(data, 'temperatureC'),
            'humidity': self._calc_stats(data, 'humidityPct'),
            'moisture': self._calc_stats(data, 'moisturePct'),
            'gas': self._calc_stats(data, 'gasPpm')
        }
    
    def _calc_trend(self, data, metric):
        if len(data) < 40:
            return {'direction': 'stable', 'change': 0, 'percentChange': '0%'}
        
        older = data[-40:-20]
        recent = data[-20:]
        
        old_avg = sum(d.get(metric, 0) for d in older) / len(older)
        new_avg = sum(d.get(metric, 0) for d in recent) / len(recent)
        
        change = new_avg - old_avg
        percent = (change / old_avg * 100) if old_avg != 0 else 0
        
        return {
            'direction': 'increasing' if change > 0 else 'decreasing' if change < 0 else 'stable',
            'change': round(change, 2),
            'percentChange': f'{percent:.2f}%'
        }
    
    def _calc_all_trends(self, data):
        return {
            'temperature': self._calc_trend(data, 'temperatureC'),
            'humidity': self._calc_trend(data, 'humidityPct'),
            'moisture': self._calc_trend(data, 'moisturePct'),
            'gas': self._calc_trend(data, 'gasPpm')
        }
