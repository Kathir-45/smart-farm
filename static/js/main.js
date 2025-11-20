// Socket.IO Connection with reconnection options
const socket = io('/', {
    reconnection: true,
    reconnectionDelay: 1000,
    reconnectionAttempts: 10,
    transports: ['websocket', 'polling'],  // Prefer websocket
    upgrade: true
});

// State
let isDemo = false;  // Default to Real-time mode
let sensorData = [];
let chart = null;
let visibleSeries = {
    temp: true,
    humidity: true,
    moisture: true,
    gas: true
};
let lastChartUpdate = 0;
const CHART_UPDATE_INTERVAL = 2000; // Update chart every 2 seconds

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initChart();
    loadTheme();
    setupSocketListeners();
    loadTelegramStatus();
    setupModeToggle();
    
    // Initialize all values to - until first data arrives
    document.getElementById('tempValue').textContent = '-';
    document.getElementById('humidityValue').textContent = '-';
    document.getElementById('moistureValue').textContent = '-';
    document.getElementById('gasValue').textContent = '-';
    document.getElementById('tempTrend').textContent = '-';
    document.getElementById('humidityTrend').textContent = '-';
    document.getElementById('moistureTrend').textContent = '-';
    document.getElementById('gasTrend').textContent = '-';
});

// Socket.IO Listeners
function setupSocketListeners() {
    socket.on('connect', () => {
        console.log('✅ Connected to server');
        document.getElementById('statusBadge').textContent = 'Connected';
        document.getElementById('statusBadge').className = 'badge badge-green';
        
        // Re-send mode preference on reconnect
        const mode = isDemo ? 'demo' : 'realtime';
        socket.emit('control', { mode: mode });
        console.log('📡 Mode set to:', mode);
    });
    
    socket.on('disconnect', () => {
        console.log('❌ Disconnected from server');
        document.getElementById('statusBadge').textContent = 'Disconnected';
        document.getElementById('statusBadge').className = 'badge badge-red';
    });
    
    socket.on('reconnect', (attemptNumber) => {
        console.log('🔄 Reconnected after', attemptNumber, 'attempts');
    });
    
    socket.on('reading', (data) => {
        console.log('📊 Received reading:', data);  // Debug log
        
        // Flash the status badge to show data received
        const badge = document.getElementById('statusBadge');
        badge.style.opacity = '0.5';
        setTimeout(() => badge.style.opacity = '1', 100);
        
        updateSensorDisplay(data);
        addToChart(data);
        document.getElementById('lastUpdated').textContent = 
            `Last updated: ${new Date().toLocaleTimeString()}`;
    });
    
    socket.on('pump', (data) => {
        updatePumpDisplay(data.state);
    });
    
    socket.on('automation', (data) => {
        updateAutomationDisplay(data);
    });
    
    socket.on('alert', (alert) => {
        showNotification(alert);
    });
}

// Update Sensor Display
function updateSensorDisplay(data) {
    // Display "-" for sensors not connected (value = -1)
    document.getElementById('tempValue').textContent = 
        data.temperatureC < 0 ? '-' : data.temperatureC.toFixed(1);
    document.getElementById('humidityValue').textContent = 
        data.humidityPct < 0 ? '-' : data.humidityPct.toFixed(0);
    document.getElementById('moistureValue').textContent = 
        data.moisturePct < 0 ? '-' : data.moisturePct.toFixed(0);
    document.getElementById('gasValue').textContent = 
        data.gasPpm < 0 ? '-' : data.gasPpm.toFixed(0);
    
    // Update trends for all sensors (will show - for disconnected ones)
    if (sensorData.length > 1) {
        const prev = sensorData[sensorData.length - 1];
        updateTrend('temp', data.temperatureC, prev.temperatureC);
        updateTrend('humidity', data.humidityPct, prev.humidityPct);
        updateTrend('moisture', data.moisturePct, prev.moisturePct);
        updateTrend('gas', data.gasPpm, prev.gasPpm);
    } else {
        // First data point, show - for trends
        document.getElementById('tempTrend').textContent = '-';
        document.getElementById('humidityTrend').textContent = '-';
        document.getElementById('moistureTrend').textContent = '-';
        document.getElementById('gasTrend').textContent = '-';
    }
}

function updateTrend(id, current, previous) {
    const element = document.getElementById(id + 'Trend');
    
    // If sensor is disconnected, show -
    if (current < 0) {
        element.textContent = '-';
        element.style.color = '#6b7280';
        return;
    }
    
    const diff = current - previous;
    const arrow = diff > 0 ? '↑' : diff < 0 ? '↓' : '→';
    const color = diff > 0 ? '#10b981' : diff < 0 ? '#ef4444' : '#6b7280';
    element.textContent = `${arrow} ${Math.abs(diff).toFixed(1)}`;
    element.style.color = color;
}

// Chart Functions
function initChart() {
    const ctx = document.getElementById('sensorChart').getContext('2d');
    chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: '#ef4444',
                    backgroundColor: 'rgba(239, 68, 68, 0.1)',
                    tension: 0.4,
                    hidden: !visibleSeries.temp
                },
                {
                    label: 'Humidity (%)',
                    data: [],
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    tension: 0.4,
                    hidden: !visibleSeries.humidity
                },
                {
                    label: 'Moisture (%)',
                    data: [],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    tension: 0.4,
                    hidden: !visibleSeries.moisture
                },
                {
                    label: 'Gas (ppm)',
                    data: [],
                    borderColor: '#a855f7',
                    backgroundColor: 'rgba(168, 85, 247, 0.1)',
                    tension: 0.4,
                    yAxisID: 'y1',
                    hidden: !visibleSeries.gas
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            animation: {
                duration: 750,
                easing: 'easeInOutQuart'
            },
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                x: {
                    display: true,
                    grid: { display: false },
                    ticks: {
                        maxTicksLimit: 7,
                        autoSkip: true
                    }
                },
                y: {
                    display: true,
                    position: 'left'
                },
                y1: {
                    display: true,
                    position: 'right',
                    grid: { drawOnChartArea: false }
                }
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            }
        }
    });
}

function addToChart(data) {
    sensorData.push(data);
    if (sensorData.length > 60) {
        sensorData.shift();
    }
    
    // Throttle chart updates to prevent continuous refreshing
    const now = Date.now();
    if (now - lastChartUpdate < CHART_UPDATE_INTERVAL) {
        return; // Skip this update
    }
    lastChartUpdate = now;
    
    const time = new Date(data.timestamp).toLocaleTimeString();
    
    chart.data.labels.push(time);
    // Use null for missing sensors (value = -1) so chart doesn't plot them
    chart.data.datasets[0].data.push(data.temperatureC < 0 ? null : data.temperatureC);
    chart.data.datasets[1].data.push(data.humidityPct < 0 ? null : data.humidityPct);
    chart.data.datasets[2].data.push(data.moisturePct < 0 ? null : data.moisturePct);
    chart.data.datasets[3].data.push(data.gasPpm < 0 ? null : data.gasPpm);
    
    if (chart.data.labels.length > 60) {
        chart.data.labels.shift();
        chart.data.datasets.forEach(ds => ds.data.shift());
    }
    
    chart.update('active'); // Smooth animation
}

function toggleSeries(series) {
    const index = { temp: 0, humidity: 1, moisture: 2, gas: 3 }[series];
    const dataset = chart.data.datasets[index];
    const isHidden = dataset.hidden;
    dataset.hidden = !isHidden;
    visibleSeries[series] = isHidden;
    chart.update();
    
    // Update the specific button that was clicked
    const btn = document.querySelector(`[onclick="toggleSeries('${series}')"]`);
    if (btn) {
        btn.className = isHidden ? 'badge badge-green' : 'badge badge-yellow';
        const seriesNames = { temp: 'Temp', humidity: 'Humidity', moisture: 'Moisture', gas: 'Gas' };
        btn.textContent = `${seriesNames[series]}: ${isHidden ? 'ON' : 'OFF'}`;
    }
}

// Pump Control
function togglePump() {
    const currentState = document.getElementById('pumpBtn').textContent.includes('ON');
    socket.emit('control', { pump: currentState });
}

function updatePumpDisplay(state) {
    const btn = document.getElementById('pumpBtn');
    const status = document.getElementById('pumpStatus');
    
    btn.textContent = state ? 'Turn OFF' : 'Turn ON';
    btn.className = state ? 'btn btn-secondary' : 'btn btn-primary';
    
    status.innerHTML = `Status: <span class="badge ${state ? 'badge-green' : 'badge-red'}">${state ? 'ON' : 'OFF'}</span>`;
}

function updateAutomation() {
    const enabled = document.getElementById('autoEnabled').checked;
    const low = parseInt(document.getElementById('autoLow').value);
    const high = parseInt(document.getElementById('autoHigh').value);
    
    socket.emit('control', {
        automation: { enabled, low, high }
    });
}

function updateAutomationDisplay(automation) {
    document.getElementById('autoEnabled').checked = automation.enabled;
    document.getElementById('autoLow').value = automation.low;
    document.getElementById('autoHigh').value = automation.high;
}

// Mode Toggle
function setupModeToggle() {
    const btn = document.getElementById('modeToggle');
    // Default to real-time mode
    btn.textContent = '📡 Real-time';
    btn.className = 'badge badge-green';
    socket.emit('control', { mode: 'realtime' });
    
    // Load saved mode from localStorage
    const savedMode = localStorage.getItem('mode');
    if (savedMode === 'demo') {
        isDemo = true;
        btn.textContent = '🎮 Demo';
        btn.className = 'badge badge-yellow';
        socket.emit('control', { mode: 'demo' });
    }
    
    btn.addEventListener('click', () => {
        isDemo = !isDemo;
        const mode = isDemo ? 'demo' : 'realtime';
        btn.textContent = isDemo ? '🎮 Demo' : '📡 Real-time';
        btn.className = isDemo ? 'badge badge-yellow' : 'badge badge-green';
        
        // Save mode and notify backend
        localStorage.setItem('mode', mode);
        socket.emit('control', { mode: mode });
        console.log('Mode switched to:', mode);
    });
}

// Theme Toggle
function loadTheme() {
    const saved = localStorage.getItem('theme');
    if (saved === 'light') {
        document.body.classList.remove('dark');
        document.getElementById('themeToggle').textContent = 'Light Mode';
    }
}

document.getElementById('themeToggle').addEventListener('click', () => {
    document.body.classList.toggle('dark');
    const isDark = document.body.classList.contains('dark');
    document.getElementById('themeToggle').textContent = isDark ? 'Dark Mode' : 'Light Mode';
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
});

// AI Functions
function switchTab(tab) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
    
    event.target.classList.add('active');
    document.getElementById(tab + 'Tab').classList.add('active');
}

function setQuestion(text) {
    document.getElementById('questionInput').value = text;
}

async function askQuestion() {
    const question = document.getElementById('questionInput').value.trim();
    if (!question) return;
    
    showAILoading('Analyzing...');
    
    const response = await fetch('/api/whatif/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
    });
    
    const result = await response.json();
    displayAIResult(result);
}

async function predictFuture() {
    const metric = document.getElementById('predictMetric').value;
    const hoursAhead = parseInt(document.getElementById('predictHours').value);
    
    showAILoading('Predicting...');
    
    const response = await fetch('/api/whatif/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ metric, hoursAhead })
    });
    
    const result = await response.json();
    displayAIResult(result);
}

async function analyzeScenario() {
    const scenario = {
        name: document.getElementById('scenarioName').value,
        changes: {
            temperature: document.getElementById('scenarioTemp').value,
            humidity: document.getElementById('scenarioHumidity').value,
            moisture: document.getElementById('scenarioMoisture').value,
            irrigation: document.getElementById('scenarioIrrigation').value
        },
        duration: document.getElementById('scenarioDuration').value
    };
    
    if (!scenario.name) return;
    
    showAILoading('Analyzing scenario...');
    
    const response = await fetch('/api/whatif/scenario', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario })
    });
    
    const result = await response.json();
    displayAIResult(result);
}

async function getOptimization() {
    showAILoading('Generating optimization plan...');
    
    const response = await fetch('/api/whatif/optimize');
    const result = await response.json();
    displayAIResult(result);
}

function showAILoading(message) {
    const resultDiv = document.getElementById('aiResult');
    resultDiv.className = 'ai-result';
    resultDiv.innerHTML = `<div style="text-align: center; padding: 2rem;">${message}</div>`;
}

function displayAIResult(result) {
    const resultDiv = document.getElementById('aiResult');
    
    if (result.success) {
        const content = result.analysis || result.prediction || result.recommendations;
        const formatted = formatAIResponse(content);
        
        resultDiv.innerHTML = `
            <div class="result-header">
                <strong>✨ AI Analysis</strong>
                <button class="result-close" onclick="hideAIResult()">✕</button>
            </div>
            <div class="result-content">${formatted}</div>
            ${result.dataPoints ? `<div class="text-muted" style="margin-top: 0.75rem;">Based on ${result.dataPoints} data points</div>` : ''}
        `;
    } else {
        resultDiv.innerHTML = `
            <div class="result-header">
                <strong>⚠️ Error</strong>
                <button class="result-close" onclick="hideAIResult()">✕</button>
            </div>
            <div class="result-content" style="color: var(--red);">${result.error}</div>
        `;
    }
}

function formatAIResponse(text) {
    return text
        .split('\n')
        .map(line => {
            const trimmed = line.trim();
            
            // Headers with emojis
            if (trimmed.match(/^[🎯📊✅⚠️💡🔮📈⚡🧪]/)) {
                return `<div style="font-weight: 600; color: var(--purple); margin-top: 1rem; margin-bottom: 0.5rem;">${trimmed}</div>`;
            }
            
            // Bullet points
            if (trimmed.startsWith('•') || trimmed.startsWith('-')) {
                return `<div style="margin-left: 1.5rem; color: var(--text-secondary);">${trimmed}</div>`;
            }
            
            // Numbered items
            if (trimmed.match(/^[1-3]️⃣/)) {
                return `<div style="font-weight: 600; margin-top: 1rem; padding-top: 1rem; border-top: 1px solid var(--border-color);">${trimmed}</div>`;
            }
            
            // Priority/Impact lines
            if (trimmed.includes('Priority:') || trimmed.includes('Impact:')) {
                return `<div style="font-size: 0.875rem; margin-left: 1.5rem; color: var(--text-secondary);">${trimmed}</div>`;
            }
            
            // Empty lines
            if (!trimmed) return '<div style="height: 0.5rem;"></div>';
            
            return `<div>${trimmed}</div>`;
        })
        .join('');
}

function hideAIResult() {
    document.getElementById('aiResult').className = 'ai-result hidden';
}

// Telegram Status
async function loadTelegramStatus() {
    try {
        const response = await fetch('/api/telegram/status');
        const data = await response.json();
        
        document.getElementById('botStatus').textContent = 
            data.botToken === 'configured' ? '✓ Connected' : '⚠ Not configured';
        document.getElementById('botStatus').style.color = 
            data.botToken === 'configured' ? 'var(--green)' : 'var(--yellow)';
        document.getElementById('subscriberCount').textContent = data.subscribers;
    } catch (error) {
        console.error('Failed to load Telegram status:', error);
    }
}

// Export Data
async function exportData(format) {
    try {
        const response = await fetch('/api/export', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ format })
        });
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `sensor-data-${Date.now()}.${format}`;
        a.click();
    } catch (error) {
        console.error('Export failed:', error);
    }
}

// Notifications
function showNotification(alert) {
    // Could use browser notifications here
    console.log('Alert:', alert);
}
