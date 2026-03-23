# 🌤 SkyPulse — Weather Forecast App

A beautiful Flask web app powered by the OpenWeatherMap API.

## Features
- 🌡 **Real-time current weather** — temp, feels like, humidity, pressure, wind, visibility, cloud cover
- ⏱ **24-hour hourly forecast** (3-hour slots)
- 📅 **5-day daily forecast** with min/max temps
- 🌿 **Air Quality Index (AQI)**
- 🌅 **Sunrise & sunset times**
- 🗺 **Interactive location map** (OpenStreetMap)
- 📍 **Browser geolocation** — auto-detect your city
- 🔍 **City autocomplete** as you type
- °C / °F **unit toggle**
- Stunning dark glassmorphism UI

---

## Setup

### 1. Clone / Download the project
```bash
cd weather_app
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate       # Linux / macOS
venv\Scripts\activate          # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set your API key

**Option A — .env file (recommended)**
```bash
cp .env.example .env
# Edit .env and replace "your_api_key_here" with your actual key
```

**Option B — Environment variable**
```bash
export OPENWEATHER_API_KEY=your_api_key_here   # Linux/macOS
set    OPENWEATHER_API_KEY=your_api_key_here   # Windows CMD
```

> Get a free API key at https://openweathermap.org/api

### 5. Run the app
```bash
python app.py
```

Open your browser at **http://127.0.0.1:5000**

---

## Project Structure
```
weather_app/
├── app.py               ← Flask backend (API routes)
├── requirements.txt     ← Python dependencies
├── .env.example         ← Template for API key
└── templates/
    └── index.html       ← Full frontend (HTML + CSS + JS)
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main UI |
| GET | `/api/weather?city=London&units=metric` | Full weather data |
| GET | `/api/suggestions?q=Lon` | City autocomplete |

`units` can be `metric` (°C, m/s) or `imperial` (°F, mph).
