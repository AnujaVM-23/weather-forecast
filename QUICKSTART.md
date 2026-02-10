# Quick Start Guide - Weather Forecasting Application

## 🚀 5-Minute Setup

### Step 1: Prerequisites Check
```bash
python --version  # Should be 3.8 or higher
pip --version
```

### Step 2: Install Dependencies (Windows)
```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Generate Data & Train Models (3-5 minutes)
```bash
# Generate 3 years of historical weather data
python generate_data.py

# Train ARIMA and Random Forest models
python train_model.py
```

### Step 4: Get OpenWeatherMap API Key
1. Visit: https://openweathermap.org/api
2. Sign up (free tier available)
3. Copy your API key
4. Open `config.py` and paste your key:
```python
API_KEY = 'your_actual_api_key_here'
```

### Step 5: Start the Server
```bash
python app.py
```

### Step 6: Open Dashboard
Visit: http://localhost:5000

---

## 📊 Using the Dashboard

### Current Weather Tab
- Search any city worldwide
- View real-time temperature, humidity, pressure
- See "feels like" temperature
- Check wind speed

### Forecast Tab
- View 7-day forecast
- See interactive temperature chart
- Check rain probability
- Compare high/low temps

### Analytics Tab
- Historical statistics
- Temperature distribution
- Pressure & humidity trends
- 3-year data analysis

---

## 🔧 API Quick Reference

### Get Current Weather
```bash
curl "http://localhost:5000/api/weather/current?lat=40.7128&lon=-74.0060"
```

### Get 7-Day Forecast
```bash
curl "http://localhost:5000/api/weather/forecast?lat=40.7128&lon=-74.0060"
```

### Get ML Predictions
```bash
curl "http://localhost:5000/api/weather/prediction?days=7"
```

### Search Location
```bash
curl "http://localhost:5000/api/locations/search?q=Paris"
```

---

## 🐛 Troubleshooting

### Issue: "Models not found"
→ Run: `python train_model.py`

### Issue: "API_KEY error"
→ Update `config.py` with your actual API key from openweathermap.org

### Issue: "Location not found"
→ Try full city name: "London" instead of "LD"

### Issue: Port 5000 already in use
→ Change in app.py: `app.run(port=5001)`

---

## 📁 Project Structure Overview

```
weatherapp/
├── backend/
│   ├── app.py .................. Flask server (main application)
│   ├── config.py ............... Configuration with API key
│   ├── train_model.py .......... ML model training
│   ├── generate_data.py ........ Historical data generator
│   ├── utils.py ................ Utility functions
│   └── requirements.txt ........ Dependencies
│
├── data/
│   └── weather_data.csv ........ Historical weather (3 years)
│
├── models/
│   ├── arima_model.pkl ......... ARIMA time series model
│   ├── rf_model.pkl ............ Random Forest model
│   └── scaler_*.pkl ............ Data normalization
│
├── templates/
│   └── index.html .............. Dashboard UI
│
└── README.md ................... Full documentation
```

---

## ✨ Key Features

✓ Real-time weather from OpenWeatherMap API
✓ 7-day forecasts with hourly details
✓ Machine Learning predictions (ARIMA + Random Forest)
✓ Location search globally (geopy integration)
✓ Interactive Plotly charts
✓ Historical analytics & trends
✓ Heat index calculation
✓ Anomaly detection
✓ REST API endpoints
✓ Responsive modern dashboard

---

## 🌍 Preset Locations

Default locations available:
- New York (40.7128, -74.0060)
- London (51.5074, -0.1278)
- Tokyo (35.6762, 139.6503)
- Sydney (-33.8688, 151.2093)

Add more in `config.py` → `DEFAULT_LOCATIONS`

---

## 📈 Machine Learning Models

### ARIMA (Auto-Regressive Integrated Moving Average)
- Time series forecasting
- 5-day auto-regressive, 1-day difference
- Good for short-term predictions

### Random Forest
- 100 decision trees
- Features: 7-day rolling means, lagged values
- Better accuracy for longer predictions

---

## 🔌 Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/weather/current` | Current weather |
| GET | `/api/weather/forecast` | 7-day forecast |
| GET | `/api/weather/prediction` | ML predictions |
| GET | `/api/locations` | Preset locations |
| GET | `/api/locations/search` | Search location |
| GET | `/api/analytics` | Historical stats |
| GET | `/api/health` | Server status |

---

## 🚀 Next Steps

1. ✅ Get your app running
2. 📍 Add more locations to presets
3. 🔑 Set up production API key
4. 📊 Explore the analytics
5. 🌐 Deploy to cloud (Heroku/AWS)
6. 🤖 Train models with real data

---

## 💡 Pro Tips

- Update config.py before each deployment
- Run `python train_model.py` weekly for better predictions
- Check `/api/health` to verify server status
- Use postman to test API endpoints
- Check browser console for frontend errors

---

## 📞 Support

- Check README.md for detailed docs
- Review Flask logs for errors
- Verify API key is valid at openweathermap.org
- Ensure internet connection for live API calls

---

**Happy forecasting!** ☀️⛅🌧️

Last updated: February 2, 2026
