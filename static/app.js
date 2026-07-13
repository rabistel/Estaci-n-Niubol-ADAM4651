// Global Variables
let historyChart = null;
let updateInterval = null;

// DOM Elements
const elStatusDot = document.getElementById('status-indicator');
const elStatusText = document.getElementById('status-text');
const elLastUpdate = document.getElementById('last-update-time');

const elValTemp = document.getElementById('val-temp');
const elValHumidity = document.getElementById('val-humidity');
const elValPressure = document.getElementById('val-pressure');
const elValWindSpeed = document.getElementById('val-wind-speed');
const elValWindDir = document.getElementById('val-wind-dir');
const elValRain = document.getElementById('val-rain');

const elWindArrow = document.getElementById('wind-dir-arrow');
const elLimitSelect = document.getElementById('history-limit-select');
const elBtnRefresh = document.getElementById('btn-refresh');

// Initialize Dashboard
document.addEventListener('DOMContentLoaded', () => {
    initChart();
    fetchData();
    
    // Set polling interval (every 3 minutes)
    updateInterval = setInterval(fetchData, 180000);
    
    // Event listeners
    elLimitSelect.addEventListener('change', fetchHistory);
    elBtnRefresh.addEventListener('click', () => {
        // Simple rotation animation on click
        const svg = elBtnRefresh.querySelector('svg');
        svg.style.transform = 'rotate(360deg)';
        svg.style.transition = 'transform 0.5s ease';
        setTimeout(() => { svg.style.transform = 'none'; svg.style.transition = 'none'; }, 500);
        
        fetchData();
    });
});

// Main data fetching function
async function fetchData() {
    try {
        const response = await fetch('/api/current');
        if (!response.ok) throw new Error('API server returned error status');
        
        const data = await response.json();
        
        if (data) {
            updateDashboardCards(data);
            setConnectionStatus(true);
        } else {
            setConnectionStatus(false, 'Sin Datos');
        }
    } catch (error) {
        console.error('Error fetching current data:', error);
        setConnectionStatus(false);
    }
    
    // Always update history to sync charts
    fetchHistory();
}

// Update DOM elements for the cards
function updateDashboardCards(data) {
    // Basic values
    animateValue(elValTemp, parseFloat(elValTemp.innerText) || 0, data.temperature, 1);
    animateValue(elValHumidity, parseFloat(elValHumidity.innerText) || 0, data.humidity, 1);
    animateValue(elValPressure, parseFloat(elValPressure.innerText) || 0, data.pressure, 1);
    animateValue(elValWindSpeed, parseFloat(elValWindSpeed.innerText) || 0, data.wind_speed, 2);
    
    // Wind direction and angle
    elValWindDir.innerText = data.wind_direction;
    if (elWindArrow) {
        // Rotate arrow (Offset by 180 degrees so pointing UP indicates North)
        elWindArrow.style.transform = `rotate(${data.wind_direction}deg)`;
    }
    
    // Rainfall
    elValRain.innerText = data.rainfall;
    
    // Update timestamp
    const now = new Date();
    const timeStr = now.toTimeString().split(' ')[0];
    elLastUpdate.innerText = `Última lectura: ${timeStr}`;
}

// Set online/offline visual styles
function setConnectionStatus(isOnline, label = '') {
    if (isOnline) {
        elStatusDot.className = 'status-dot status-online';
        elStatusText.innerText = label || 'En Línea';
    } else {
        elStatusDot.className = 'status-dot status-offline';
        elStatusText.innerText = label || 'Desconectado';
    }
}

// Animate values for smooth premium feel
function animateValue(obj, start, end, decimals) {
    if (isNaN(start)) start = 0;
    if (isNaN(end)) return;
    if (start === end) {
        obj.innerText = end.toFixed(decimals);
        return;
    }
    
    const duration = 800; // ms
    const range = end - start;
    let minTimer = 50;
    let stepTime = Math.abs(Math.floor(duration / (range * 10)));
    stepTime = Math.max(stepTime, minTimer);
    
    const startTime = new Date().getTime();
    const endTime = startTime + duration;
    let timer;
    
    function run() {
        const now = new Date().getTime();
        const remaining = Math.max((endTime - now) / duration, 0);
        const value = end - (remaining * range);
        obj.innerText = value.toFixed(decimals);
        if (value === end) {
            clearInterval(timer);
        }
    }
    
    timer = setInterval(run, stepTime);
    run();
}

// Initialize historical chart
function initChart() {
    const ctx = document.getElementById('historyChart').getContext('2d');
    
    // Chart.js styling variables
    const gridColor = 'rgba(0, 0, 0, 0.04)';
    const textColor = '#4B5563';
    
    historyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Temperatura (°C)',
                    data: [],
                    borderColor: 'rgba(249, 115, 22, 1)',
                    backgroundColor: 'rgba(249, 115, 22, 0.08)',
                    borderWidth: 2,
                    tension: 0.35,
                    fill: true,
                    yAxisID: 'y-temp'
                },
                {
                    label: 'Humedad (%)',
                    data: [],
                    borderColor: 'rgba(56, 189, 248, 1)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.35,
                    yAxisID: 'y-humidity'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        color: textColor,
                        font: {
                            family: 'Outfit',
                            size: 12
                        },
                        padding: 15
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleColor: '#fff',
                    bodyColor: '#e2e8f0',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    titleFont: { family: 'Outfit', weight: 'bold' },
                    bodyFont: { family: 'Outfit' }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: gridColor
                    },
                    ticks: {
                        color: textColor,
                        font: { family: 'Outfit' },
                        maxRotation: 45,
                        autoSkip: true,
                        maxTicksLimit: 10
                    }
                },
                'y-temp': {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    grid: {
                        color: gridColor
                    },
                    ticks: {
                        color: 'rgba(249, 115, 22, 0.85)',
                        font: { family: 'Outfit' }
                    },
                    title: {
                        display: true,
                        text: 'Temp (°C)',
                        color: 'rgba(249, 115, 22, 0.85)',
                        font: { family: 'Outfit', weight: 500 }
                    }
                },
                'y-humidity': {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: {
                        drawOnChartArea: false // prevent grid line clutter
                    },
                    ticks: {
                        color: 'rgba(56, 189, 248, 0.85)',
                        font: { family: 'Outfit' }
                    },
                    title: {
                        display: true,
                        text: 'Humedad (%)',
                        color: 'rgba(56, 189, 248, 0.85)',
                        font: { family: 'Outfit', weight: 500 }
                    }
                }
            }
        }
    });
}

// Fetch historical data and render on chart
async function fetchHistory() {
    try {
        const limit = elLimitSelect.value;
        const response = await fetch(`/api/history?limit=${limit}`);
        if (!response.ok) throw new Error('API server returned error status');
        
        const readings = await response.json();
        
        if (readings && readings.length > 0) {
            updateChart(readings);
        }
    } catch (error) {
        console.error('Error fetching historical data:', error);
    }
}

// Update Chart.js datasets
function updateChart(readings) {
    if (!historyChart) return;
    
    // Extract labels (DD/MM HH:MM)
    const labels = readings.map(r => {
        const parts = r.timestamp.split(' ');
        if (parts.length < 2) return r.timestamp;
        const dateParts = parts[0].split('-'); // YYYY-MM-DD
        const timeParts = parts[1].split(':'); // HH:MM:SS
        if (dateParts.length === 3 && timeParts.length >= 2) {
            return `${dateParts[2]}/${dateParts[1]} ${timeParts[0]}:${timeParts[1]}`;
        }
        return r.timestamp;
    });
    
    const temps = readings.map(r => r.temperature);
    const humidities = readings.map(r => r.humidity);
    
    // Set datasets
    historyChart.data.labels = labels;
    historyChart.data.datasets[0].data = temps;
    historyChart.data.datasets[1].data = humidities;
    
    // Update chart without resetting animation completely if possible
    historyChart.update('none'); // 'none' updates data instantly, smooth transitions are handled internally
}
