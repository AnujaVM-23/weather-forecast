# Real-Time Weather Forecasting Application

A sophisticated weather forecasting application that integrates live weather data from OpenWeatherMap API with machine learning predictions. The system provides accurate forecasts, visual analytics, and location-based predictions using ARIMA and Random Forest models.

## Features

✨ **Core Features:**
- 🌍 Real-time weather data from OpenWeatherMap API
- 🤖 Machine Learning predictions using ARIMA & Random Forest models
- 📊 Visual analytics with Plotly charts
- 🗺️ Location-based forecasting (search or preset locations)
- 📱 Responsive modern dashboard
- 🔄 7-day weather forecast with hourly details
- 📈 Historical data analytics and trends
- 🌐 Geolocation support for location searching

## Project Structure

```
weatherapp/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── config.py              # Configuration settings
│   ├── train_model.py         # ML model training script
│   ├── generate_data.py       # Historical data generation
│   └── requirements.txt       # Python dependencies
├── frontend/
│   ├── package.json           # Node.js dependencies
│   └── ... (Vue.js/React setup)
├── templates/
│   └── index.html            # Main dashboard HTML
├── static/
│   ├── css/                  # Stylesheets
│   ├── js/                   # Frontend JavaScript
│   └── images/               # Images and icons
├── data/
│   └── weather_data.csv      # Historical weather dataset
└── models/
    ├── arima_model.pkl       # Trained ARIMA model
    ├── rf_model.pkl          # Random Forest model
    └── scalers/              # Data normalization scalers
```

## Technology Stack

**Backend:**
- Flask 2.3.3 - Web framework
- TensorFlow 2.13.0 - Deep learning
- scikit-learn 1.3.0 - Machine learning
- statsmodels 0.14.0 - Time series (ARIMA)
- pandas & numpy - Data processing
- requests - API calls
- geopy - Location geocoding

**Frontend:**
- HTML5 & CSS3
- Plotly.js - Interactive charts
- Font Awesome - Icons
- Vanilla JavaScript - No build step required

**APIs:**
- OpenWeatherMap API (Current & Forecast)
- OpenWeatherMap One Call API (Advanced forecast)
- Nominatim (Geolocation)

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- OpenWeatherMap API key (free tier available)

### Step 1: Clone Repository
```bash
cd weatherapp
```

### Step 2: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Configure API Key
Edit `backend/config.py`:
```python
API_KEY = 'your_actual_openweather_api_key_here'
```

Get your free API key: https://openweathermap.org/api

### Step 4: Generate Historical Data
```bash
python backend/generate_data.py
```

This creates `data/weather_data.csv` with 3 years of synthetic weather data.

### Step 5: Train ML Models
```bash
python backend/train_model.py
```

This trains ARIMA and Random Forest models and saves them to `models/`.

Output:
- `models/arima_model.pkl` - Time series forecasting model
- `models/rf_model.pkl` - Machine learning prediction model
- `models/scaler_*.pkl` - Data normalization scalers

### Step 6: Start the Flask Server
```bash
python backend/app.py
```

Server runs on: `http://localhost:5000`

## API Endpoints

### Weather Endpoints

**Get Current Weather**
```
GET /api/weather/current?lat=40.7128&lon=-74.0060
```
Returns: Current temperature, humidity, pressure, wind speed, description

**Get 7-Day Forecast**
```
GET /api/weather/forecast?lat=40.7128&lon=-74.0060
```
Returns: Daily forecast with max/min temps, humidity, rain probability

**Get ML Predictions**
```
GET /api/weather/prediction?days=7
```
Returns: Machine learning based temperature predictions

### Location Endpoints

**Get Preset Locations**
```
GET /api/locations
```
Returns: Default locations (New York, London, Tokyo, Sydney)

**Search Location**
```
GET /api/locations/search?q=Paris
```
Returns: Latitude, longitude, and address of searched location

### Analytics Endpoints

**Get Historical Analytics**
```
GET /api/analytics
```
Returns: Average/max/min temperatures, humidity, pressure, data statistics

**Health Check**
```
GET /api/health
```
Returns: Server status and loaded models

## Machine Learning Models

### ARIMA Model
- **Type:** AutoRegressive Integrated Moving Average
- **Use:** Time series temperature forecasting
- **Order:** (5,1,0) - optimized for weather data
- **Output:** Point forecasts with confidence intervals

### Random Forest Model
- **Type:** Ensemble learning (100 trees)
- **Features:**
  - 7-day rolling mean temperature
  - 7-day rolling mean humidity
  - 7-day rolling mean pressure
  - 1-day lagged temperature
  - 7-day lagged temperature
- **Output:** More accurate predictions with feature importance analysis

## Frontend Dashboard

### Features
1. **Current Weather Display**
   - Real-time temperature, humidity, pressure
   - Weather icon and description
   - Wind speed and "feels like" temperature

2. **Forecast Tab**
   - 7-day forecast grid
   - Interactive temperature trend chart
   - Rain probability per day

3. **Analytics Tab**
   - Historical statistics
   - Temperature distribution chart
   - Pressure and humidity trends

4. **Location Search**
   - Search any city globally
   - Preset locations dropdown
   - Autocomplete support via Nominatim

## Usage Examples

### Example 1: Check Weather in London
1. Go to http://localhost:5000
2. Enter "London" in search box
3. Click "Search" or select from preset
4. View current weather, forecast, and analytics

### Example 2: Compare Multiple Locations
1. Switch between preset locations using dropdown
2. View different city forecasts
3. Analyze weather patterns

### Example 3: Programmatic API Usage
```python
import requests

# Get current weather
response = requests.get('http://localhost:5000/api/weather/current', 
                       params={'lat': 40.7128, 'lon': -74.0060})
weather = response.json()
print(f"Temperature: {weather['temperature']}°C")

# Get forecast
response = requests.get('http://localhost:5000/api/weather/forecast',
                       params={'lat': 40.7128, 'lon': -74.0060})
forecast = response.json()
for day in forecast['forecast'][:3]:
    print(f"{day['date']}: {day['temp_max']}°C")
```

## Configuration Options

**backend/config.py:**
- `API_KEY` - OpenWeatherMap API key
- `FLASK_ENV` - development/production
- `DEBUG` - Enable/disable debug mode
- `FORECAST_DAYS` - Number of days to forecast (default: 7)
- `DEFAULT_LOCATIONS` - Preset locations for dashboard

## Performance Optimization

- Data caching for API responses (implement Redis for production)
- Model predictions cached for 1 hour
- Lazy loading of charts on dashboard
- Geopy caching for location searches
- MinMax scaling for consistent data normalization

## Troubleshooting

### Issue: Models not found
**Solution:** Run `python backend/train_model.py` to generate models

### Issue: API returns 401 Unauthorized
**Solution:** Check API key in `backend/config.py` is correct and active

### Issue: "Location not found"
**Solution:** Try full city name (e.g., "New York" instead of "NY")

### Issue: Charts not displaying
**Solution:** Clear browser cache and refresh page

## Future Enhancements

- [ ] Real-time alerts for severe weather
- [ ] User authentication and saved locations
- [ ] Weather comparison between multiple cities
- [ ] Historical data archival (PostgreSQL)
- [ ] Mobile app (React Native)
- [ ] WebSocket for live updates
- [ ] Advanced ML models (LSTM, Prophet)
- [ ] Air quality index integration
- [ ] UV index warnings
- [ ] Custom forecast periods

## Deployment

### Docker Setup
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "backend/app.py"]
```

### Heroku Deployment
```bash
heroku create weather-forecasting-app
git push heroku main
heroku config:set API_KEY='your_key_here'
```

### AWS/GCP Cloud Run
See deployment documentation in `/docs/deployment.md`

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Support

For issues, questions, or suggestions:
- Create GitHub Issue
- Contact: support@weatherapp.com
- Documentation: https://docs.weatherapp.com

## Acknowledgments

- OpenWeatherMap for weather data
- Plotly for interactive visualizations
- scikit-learn community for ML tools
- Flask and Python communities

---

**Last Updated:** February 2, 2026
**Version:** 1.0.0
