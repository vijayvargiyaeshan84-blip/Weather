from flask import Flask, render_template, request, jsonify
import requests
import os
from datetime import datetime

app = Flask(__name__)

API_KEY  = os.environ.get("OPENWEATHER_API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5"
GEO_URL  = "http://api.openweathermap.org/geo/1.0"

LANGUAGES = {
    "en": "English",        "hi": "Hindi",           "ar": "Arabic",
    "zh_cn": "Chinese",     "fr": "French",          "de": "German",
    "es": "Spanish",        "it": "Italian",         "ja": "Japanese",
    "ko": "Korean",         "pt": "Portuguese",      "ru": "Russian",
    "tr": "Turkish",        "nl": "Dutch",           "pl": "Polish",
    "sv": "Swedish",        "uk": "Ukrainian",       "id": "Indonesian",
    "th": "Thai",           "vi": "Vietnamese",      "bn": "Bengali",
    "gu": "Gujarati",       "ta": "Tamil",           "te": "Telugu",
    "mr": "Marathi",        "ur": "Urdu",
}


def get_wind_direction(degrees):
    dirs = ["N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW"]
    ix = round(degrees / (360 / len(dirs))) % len(dirs)
    return dirs[ix]


@app.route("/")
def index():
    return render_template("index.html", languages=LANGUAGES)


@app.route("/api/languages")
def get_languages():
    return jsonify(LANGUAGES)


@app.route("/api/weather")
def weather():
    if not API_KEY:
        return jsonify({"error": "API key not configured. Set the OPENWEATHER_API_KEY environment variable."}), 500

    city  = request.args.get("city",  "").strip()
    units = request.args.get("units", "metric")
    lang  = request.args.get("lang",  "en")
    if lang not in LANGUAGES:
        lang = "en"
    if not city:
        return jsonify({"error": "City name is required"}), 400

    try:
        params = {"q": city, "appid": API_KEY, "units": units, "lang": lang}

        r = requests.get(f"{BASE_URL}/weather", params=params, timeout=10)
        if r.status_code == 404:
            return jsonify({"error": f"City '{city}' not found. Please try another name."}), 404
        if r.status_code == 401:
            return jsonify({"error": "Invalid API key. Set OPENWEATHER_API_KEY env variable."}), 401
        r.raise_for_status()
        current = r.json()
        lat, lon = current["coord"]["lat"], current["coord"]["lon"]

        fr = requests.get(f"{BASE_URL}/forecast", params=params, timeout=10)
        fr.raise_for_status()
        forecast_raw = fr.json()

        aq_r = requests.get(f"{BASE_URL}/air_pollution",
                            params={"lat": lat, "lon": lon, "appid": API_KEY}, timeout=10)
        aq_data = aq_r.json() if aq_r.status_code == 200 else None

        daily = {}
        for item in forecast_raw["list"]:
            date_str, time_str = item["dt_txt"].split(" ")
            if date_str not in daily and time_str == "12:00:00":
                daily[date_str] = item
        if len(daily) < 5:
            daily = {}
            for item in forecast_raw["list"]:
                date_str = item["dt_txt"].split(" ")[0]
                if date_str not in daily:
                    daily[date_str] = item

        forecast_list = []
        for date_str, item in list(daily.items())[:5]:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            forecast_list.append({
                "date": date_str, "day": dt.strftime("%a"), "full_day": dt.strftime("%A"),
                "temp_max": round(item["main"]["temp_max"]),
                "temp_min": round(item["main"]["temp_min"]),
                "description": item["weather"][0]["description"].title(),
                "icon": item["weather"][0]["icon"],
                "humidity": item["main"]["humidity"],
                "wind_speed": round(item["wind"]["speed"]),
                "pop": round(item.get("pop", 0) * 100),
            })

        hourly_list = []
        for item in forecast_raw["list"][:8]:
            hour = datetime.fromtimestamp(item["dt"]).strftime("%H:%M")
            hourly_list.append({
                "time": hour, "temp": round(item["main"]["temp"]),
                "icon": item["weather"][0]["icon"],
                "description": item["weather"][0]["description"].title(),
                "pop": round(item.get("pop", 0) * 100),
            })

        aqi_labels = {1:"Good",2:"Fair",3:"Moderate",4:"Poor",5:"Very Poor"}
        aqi_value = aqi_label = None
        if aq_data and aq_data.get("list"):
            aqi_value = aq_data["list"][0]["main"]["aqi"]
            aqi_label = aqi_labels.get(aqi_value, "Unknown")

        unit_symbol = "°C" if units == "metric" else "°F"
        speed_unit  = "m/s" if units == "metric" else "mph"

        return jsonify({
            "city": current["name"], "country": current["sys"]["country"],
            "lat": lat, "lon": lon,
            "temp": round(current["main"]["temp"]),
            "feels_like": round(current["main"]["feels_like"]),
            "temp_min": round(current["main"]["temp_min"]),
            "temp_max": round(current["main"]["temp_max"]),
            "humidity": current["main"]["humidity"],
            "pressure": current["main"]["pressure"],
            "visibility": round(current.get("visibility", 0) / 1000, 1),
            "wind_speed": round(current["wind"]["speed"]),
            "wind_deg": current["wind"].get("deg", 0),
            "wind_direction": get_wind_direction(current["wind"].get("deg", 0)),
            "description": current["weather"][0]["description"].title(),
            "icon": current["weather"][0]["icon"],
            "icon_id": current["weather"][0]["id"],
            "clouds": current["clouds"]["all"],
            "sunrise": datetime.fromtimestamp(current["sys"]["sunrise"]).strftime("%H:%M"),
            "sunset":  datetime.fromtimestamp(current["sys"]["sunset"]).strftime("%H:%M"),
            "unit_symbol": unit_symbol, "speed_unit": speed_unit,
            "units": units, "lang": lang, "lang_name": LANGUAGES.get(lang, "English"),
            "aqi": aqi_value, "aqi_label": aqi_label,
            "forecast": forecast_list, "hourly": hourly_list,
        })

    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Network error. Check your internet connection."}), 503
    except requests.exceptions.Timeout:
        return jsonify({"error": "Request timed out. Please try again."}), 504
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/suggestions")
def suggestions():
    if not API_KEY:
        return jsonify([])

    query = request.args.get("q", "").strip()
    if len(query) < 2:
        return jsonify([])
    try:
        r = requests.get(f"{GEO_URL}/direct",
                         params={"q": query, "limit": 5, "appid": API_KEY}, timeout=5)
        r.raise_for_status()
        results = []
        for item in r.json():
            name    = item["name"]
            state   = item.get("state", "")
            country = item.get("country", "")
            label   = f"{name}{', ' + state if state else ''}{', ' + country if country else ''}"
            results.append({"label": label, "city": f"{name},{country}"})
        return jsonify(results)
    except Exception:
        return jsonify([])


if __name__ == "__main__":
    print("🌤  Weather App running → http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
