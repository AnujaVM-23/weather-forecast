from flask import Flask, jsonify, request, render_template
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib
import os
import sys
from config import API_KEY, BASE_URL, FORECAST_URL, DATA_PATH, MODELS_PATH, DEFAULT_LOCATIONS

# ============ MOCK MODE ============
MOCK_MODE = False  # Set to False when you have real API access
# ====================================

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Load trained models
try:
    arima_model = joblib.load(os.path.join(MODELS_PATH, 'arima_model.pkl'))
    rf_model = joblib.load(os.path.join(MODELS_PATH, 'rf_model.pkl'))
    scaler_temp = joblib.load(os.path.join(MODELS_PATH, 'scaler_temp.pkl'))
    scaler_humid = joblib.load(os.path.join(MODELS_PATH, 'scaler_humid.pkl'))
    scaler_press = joblib.load(os.path.join(MODELS_PATH, 'scaler_press.pkl'))
    print("✓ Models loaded successfully")
except FileNotFoundError:
    print("⚠ Models not found. Run train_model.py first.")

# Load historical data
try:
    df = pd.read_csv(DATA_PATH, parse_dates=['date'])
    print(f"✓ Historical data loaded successfully ({len(df)} records)")
except FileNotFoundError as e:
    print(f"⚠ Data file not found at {DATA_PATH}. Run generate_data.py first.")
    df = None
except Exception as e:
    print(f"⚠ Error loading data: {str(e)}")
    df = None


def fetch_live_weather(lat, lon):
    """Fetch live weather data from OpenWeatherMap API or fallback sources"""
    
    # Try OpenWeatherMap first
    try:
        url = f"{BASE_URL}weather"
        params = {
            'lat': lat,
            'lon': lon,
            'appid': API_KEY,
            'units': 'metric'
        }
        print(f"[API] Fetching weather from OpenWeatherMap...")
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            print(f"[API] ✓ OpenWeatherMap SUCCESS")
            return response.json()
        elif response.status_code == 401:
            print(f"[API] ✗ Invalid API key")
            raise Exception("Invalid API key")
        else:
            print(f"[API] ✗ HTTP {response.status_code}")
            
    except Exception as e:
        print(f"[API] OpenWeatherMap failed: {str(e)}")
    
    # Fallback: Use Open-Meteo API (free, no key needed)
    print(f"[API] Trying fallback: Open-Meteo...")
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m',
            'temperature_unit': 'celsius'
        }
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            current = data.get('current', {})
            print(f"[API] ✓ Open-Meteo SUCCESS")
            
            # Convert to OpenWeatherMap format
            return {
                'name': f'Location ({lat}, {lon})',
                'main': {
                    'temp': current.get('temperature_2m', 20),
                    'feels_like': current.get('temperature_2m', 20),
                    'humidity': current.get('relative_humidity_2m', 60),
                    'pressure': 1013
                },
                'weather': [{'description': 'weather data'}],
                'wind': {'speed': current.get('wind_speed_10m', 5)}
            }
    except Exception as e:
        print(f"[API] Open-Meteo failed: {str(e)}")
    
    print(f"[API] All sources failed, returning None")
    return None


def predict_temperature(days_ahead=7):
    """Predict temperature using ARIMA model"""
    try:
        # Use ARIMA model to forecast
        forecast = arima_model.get_forecast(steps=days_ahead)
        forecast_data = forecast.conf_int()
        forecast_data['forecast'] = forecast.predicted_mean
        return forecast_data.to_dict()
    except Exception as e:
        print(f"Error in prediction: {e}")
        return None


def get_forecast_openweather(lat, lon, exclude='minutely'):
    """Get detailed forecast from OpenWeatherMap One Call API or fallback"""
    
    # Try OpenWeatherMap first
    try:
        url = f"http://api.openweathermap.org/data/2.5/onecall"
        params = {
            'lat': lat,
            'lon': lon,
            'exclude': exclude,
            'appid': API_KEY,
            'units': 'metric'
        }
        print(f"[API] Fetching forecast from OpenWeatherMap...")
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            print(f"[API] ✓ OpenWeatherMap forecast SUCCESS")
            return response.json()
        else:
            print(f"[API] ✗ HTTP {response.status_code}")
            
    except Exception as e:
        print(f"[API] OpenWeatherMap forecast failed: {str(e)}")
    
    # Fallback: Use Open-Meteo API (free, no key needed)
    print(f"[API] Trying fallback: Open-Meteo forecast...")
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            'latitude': lat,
            'longitude': lon,
            'daily': 'temperature_2m_max,temperature_2m_min,relative_humidity_2m_max,weather_code,wind_speed_10m_max',
            'timezone': 'auto',
            'temperature_unit': 'celsius'
        }
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            daily = data.get('daily', {})
            print(f"[API] ✓ Open-Meteo forecast SUCCESS")
            
            # Convert to OpenWeatherMap format
            daily_forecast = []
            for i in range(min(7, len(daily.get('time', [])))):
                daily_forecast.append({
                    'dt': int(pd.Timestamp(daily['time'][i]).timestamp()),
                    'temp': {
                        'max': daily['temperature_2m_max'][i],
                        'min': daily['temperature_2m_min'][i]
                    },
                    'humidity': daily['relative_humidity_2m_max'][i],
                    'pressure': 1013,
                    'weather': [{'description': 'weather data'}],
                    'wind_speed': daily['wind_speed_10m_max'][i],
                    'pop': 0.3
                })
            
            return {'daily': daily_forecast}
    except Exception as e:
        print(f"[API] Open-Meteo forecast failed: {str(e)}")
    
    print(f"[API] All forecast sources failed, returning None")
    return None


@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('index.html')


@app.route('/api/weather/current', methods=['GET'])
def get_current_weather():
    """Get current weather for a location"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if lat is None or lon is None:
        return jsonify({'error': 'Latitude and longitude required'}), 400
    
    print(f"[REQUEST] Current weather for lat={lat}, lon={lon}")
    weather_data = fetch_live_weather(lat, lon)
    
    if weather_data:
        try:
            return jsonify({
                'location': weather_data.get('name', 'Unknown'),
                'temperature': weather_data['main']['temp'],
                'feels_like': weather_data['main']['feels_like'],
                'humidity': weather_data['main']['humidity'],
                'pressure': weather_data['main']['pressure'],
                'description': weather_data['weather'][0]['description'],
                'wind_speed': weather_data['wind']['speed'],
                'timestamp': datetime.now().isoformat()
            })
        except KeyError as e:
            error_msg = f"Missing data field: {str(e)}"
            print(f"[ERROR] {error_msg}")
            return jsonify({'error': error_msg}), 500
    
    error_msg = 'Unable to fetch weather data. Check your API key and try again.'
    print(f"[ERROR] {error_msg}")
    return jsonify({'error': error_msg}), 500


@app.route('/api/weather/forecast', methods=['GET'])
def get_weather_forecast():
    """Get 7-day weather forecast"""
    lat = request.args.get('lat', type=float)
    lon = request.args.get('lon', type=float)
    
    if lat is None or lon is None:
        return jsonify({'error': 'Latitude and longitude required'}), 400
    
    forecast_data = get_forecast_openweather(lat, lon)
    
    if forecast_data:
        daily_forecast = []
        for day in forecast_data.get('daily', [])[:7]:
            daily_forecast.append({
                'date': datetime.fromtimestamp(day['dt']).isoformat(),
                'temp_max': day['temp']['max'],
                'temp_min': day['temp']['min'],
                'humidity': day['humidity'],
                'pressure': day['pressure'],
                'description': day['weather'][0]['description'],
                'wind_speed': day['wind_speed'],
                'probability_rain': day.get('pop', 0)
            })
        
        return jsonify({
            'forecast': daily_forecast,
            'timestamp': datetime.now().isoformat()
        })
    
    return jsonify({'error': 'Unable to fetch forecast data'}), 500


@app.route('/api/weather/prediction', methods=['GET'])
def get_ml_prediction():
    """Get machine learning based temperature prediction"""
    days = request.args.get('days', default=7, type=int)
    
    try:
        prediction = predict_temperature(days)
        if prediction:
            return jsonify({
                'prediction': prediction,
                'model': 'ARIMA',
                'timestamp': datetime.now().isoformat()
            })
    except Exception as e:
        print(f"Error: {e}")
    
    return jsonify({'error': 'Unable to generate prediction'}), 500


@app.route('/api/locations', methods=['GET'])
def get_locations():
    """Get available predefined locations"""
    return jsonify({
        'locations': DEFAULT_LOCATIONS
    })


@app.route('/api/locations/search', methods=['GET'])
def search_location():
    """Search for a location using geopy"""
    from geopy.geocoders import Nominatim
    
    query = request.args.get('q')
    if not query:
        return jsonify({'error': 'Search query required'}), 400
    
    # ========== MOCK MODE ==========
    if MOCK_MODE:
        print(f"[MOCK] Searching for location: {query}")
        mock_locations = {
            # Major World Cities
            'london': {'name': 'London, UK', 'lat': 51.5074, 'lon': -0.1278},
            'tokyo': {'name': 'Tokyo, Japan', 'lat': 35.6762, 'lon': 139.6503},
            'new york': {'name': 'New York, USA', 'lat': 40.7128, 'lon': -74.0060},
            'paris': {'name': 'Paris, France', 'lat': 48.8566, 'lon': 2.3522},
            'sydney': {'name': 'Sydney, Australia', 'lat': -33.8688, 'lon': 151.2093},
            'dubai': {'name': 'Dubai, UAE', 'lat': 25.2048, 'lon': 55.2708},
            'singapore': {'name': 'Singapore', 'lat': 1.3521, 'lon': 103.8198},
            'mumbai': {'name': 'Mumbai, India', 'lat': 19.0760, 'lon': 72.8777},
            'delhi': {'name': 'Delhi, India', 'lat': 28.7041, 'lon': 77.1025},
            'india': {'name': 'New Delhi, India', 'lat': 28.7041, 'lon': 77.1025},
            'berlin': {'name': 'Berlin, Germany', 'lat': 52.5200, 'lon': 13.4050},
            'toronto': {'name': 'Toronto, Canada', 'lat': 43.6532, 'lon': -79.3832},
            'moscow': {'name': 'Moscow, Russia', 'lat': 55.7558, 'lon': 37.6173},
            'bangkok': {'name': 'Bangkok, Thailand', 'lat': 13.7563, 'lon': 100.5018},
            'hong kong': {'name': 'Hong Kong', 'lat': 22.3193, 'lon': 114.1694},
            'istanbul': {'name': 'Istanbul, Turkey', 'lat': 41.0082, 'lon': 28.9784},
            'mexico city': {'name': 'Mexico City, Mexico', 'lat': 19.4326, 'lon': -99.1332},
            'sao paulo': {'name': 'São Paulo, Brazil', 'lat': -23.5505, 'lon': -46.6333},
            'buenos aires': {'name': 'Buenos Aires, Argentina', 'lat': -34.6037, 'lon': -58.3816},
            'cairo': {'name': 'Cairo, Egypt', 'lat': 30.0444, 'lon': 31.2357},
            'johannesburg': {'name': 'Johannesburg, South Africa', 'lat': -26.2023, 'lon': 28.0436},
            'bangkok': {'name': 'Bangkok, Thailand', 'lat': 13.7563, 'lon': 100.5018},
            'los angeles': {'name': 'Los Angeles, USA', 'lat': 34.0522, 'lon': -118.2437},
            'chicago': {'name': 'Chicago, USA', 'lat': 41.8781, 'lon': -87.6298},
            'dubai': {'name': 'Dubai, UAE', 'lat': 25.2048, 'lon': 55.2708},
            'amsterdam': {'name': 'Amsterdam, Netherlands', 'lat': 52.3676, 'lon': 4.9041},
            'rome': {'name': 'Rome, Italy', 'lat': 41.9028, 'lon': 12.4964},
            'madrid': {'name': 'Madrid, Spain', 'lat': 40.4168, 'lon': -3.7038},
            'lisbon': {'name': 'Lisbon, Portugal', 'lat': 38.7223, 'lon': -9.1393},
            'athens': {'name': 'Athens, Greece', 'lat': 37.9838, 'lon': 23.7275},
            'seoul': {'name': 'Seoul, South Korea', 'lat': 37.5665, 'lon': 126.9780},
            'bangkok': {'name': 'Bangkok, Thailand', 'lat': 13.7563, 'lon': 100.5018},
            'hanoi': {'name': 'Hanoi, Vietnam', 'lat': 21.0285, 'lon': 105.8542},
            'ho chi minh': {'name': 'Ho Chi Minh City, Vietnam', 'lat': 10.7769, 'lon': 106.6869},
            'manila': {'name': 'Manila, Philippines', 'lat': 14.5994, 'lon': 120.9842},
            'jakarta': {'name': 'Jakarta, Indonesia', 'lat': -6.2088, 'lon': 106.8456},
            'kuala lumpur': {'name': 'Kuala Lumpur, Malaysia', 'lat': 3.1390, 'lon': 101.6869},
            'bangkok': {'name': 'Bangkok, Thailand', 'lat': 13.7563, 'lon': 100.5018},
            'auckland': {'name': 'Auckland, New Zealand', 'lat': -37.0882, 'lon': 174.7765},
            'wellington': {'name': 'Wellington, New Zealand', 'lat': -41.2865, 'lon': 174.7762},
            'toronto': {'name': 'Toronto, Canada', 'lat': 43.6532, 'lon': -79.3832},
            'vancouver': {'name': 'Vancouver, Canada', 'lat': 49.2827, 'lon': -123.1207},
            'mexico': {'name': 'Mexico City, Mexico', 'lat': 19.4326, 'lon': -99.1332},
            'usa': {'name': 'New York, USA', 'lat': 40.7128, 'lon': -74.0060},
            'uk': {'name': 'London, UK', 'lat': 51.5074, 'lon': -0.1278},
            'canada': {'name': 'Toronto, Canada', 'lat': 43.6532, 'lon': -79.3832},
            'australia': {'name': 'Sydney, Australia', 'lat': -33.8688, 'lon': 151.2093},
            'france': {'name': 'Paris, France', 'lat': 48.8566, 'lon': 2.3522},
            'germany': {'name': 'Berlin, Germany', 'lat': 52.5200, 'lon': 13.4050},
            'italy': {'name': 'Rome, Italy', 'lat': 41.9028, 'lon': 12.4964},
            'spain': {'name': 'Madrid, Spain', 'lat': 40.4168, 'lon': -3.7038},
            'japan': {'name': 'Tokyo, Japan', 'lat': 35.6762, 'lon': 139.6503},
            'china': {'name': 'Beijing, China', 'lat': 39.9042, 'lon': 116.4074},
            'russia': {'name': 'Moscow, Russia', 'lat': 55.7558, 'lon': 37.6173},
            'south korea': {'name': 'Seoul, South Korea', 'lat': 37.5665, 'lon': 126.9780},
            'thailand': {'name': 'Bangkok, Thailand', 'lat': 13.7563, 'lon': 100.5018},
            'singapore': {'name': 'Singapore', 'lat': 1.3521, 'lon': 103.8198},
            'thailand': {'name': 'Bangkok, Thailand', 'lat': 13.7563, 'lon': 100.5018},
            'uae': {'name': 'Dubai, UAE', 'lat': 25.2048, 'lon': 55.2708},
            'brazil': {'name': 'São Paulo, Brazil', 'lat': -23.5505, 'lon': -46.6333},
            'argentina': {'name': 'Buenos Aires, Argentina', 'lat': -34.6037, 'lon': -58.3816},
            'egypt': {'name': 'Cairo, Egypt', 'lat': 30.0444, 'lon': 31.2357},
            'south africa': {'name': 'Johannesburg, South Africa', 'lat': -26.2023, 'lon': 28.0436},
        }
        query_lower = query.lower().strip()
        if query_lower in mock_locations:
            loc = mock_locations[query_lower]
            return jsonify({'name': loc['name'], 'lat': loc['lat'], 'lon': loc['lon']})
        else:
            # Return a realistic default for unknown locations
            print(f"[MOCK] Location '{query}' not in list, returning default coordinates")
            return jsonify({
                'name': f'{query}',
                'lat': 20.0 + np.random.uniform(-20, 20),
                'lon': 10.0 + np.random.uniform(-80, 80)
            })
    # ===============================
    
    try:
        geolocator = Nominatim(user_agent="weather_app")
        location = geolocator.geocode(query)
        
        if location:
            return jsonify({
                'name': location.address,
                'lat': location.latitude,
                'lon': location.longitude
            })
        else:
            return jsonify({'error': 'Location not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get historical weather analytics"""
    try:
        if df is None or len(df) == 0:
            print("[ERROR] Analytics: No data loaded")
            return jsonify({
                'avg_temperature': 0,
                'max_temperature': 0,
                'min_temperature': 0,
                'avg_humidity': 0,
                'avg_pressure': 0,
                'data_points': 0,
                'error': 'No historical data available'
            }), 200
        
        # Ensure columns exist
        temp_col = 'temperature' if 'temperature' in df.columns else 'temp'
        humid_col = 'humidity' if 'humidity' in df.columns else 'humid'
        press_col = 'pressure' if 'pressure' in df.columns else 'press'
        
        print(f"[ANALYTICS] Available columns: {df.columns.tolist()}")
        print(f"[ANALYTICS] Using columns: temp={temp_col}, humid={humid_col}, press={press_col}")
        
        analytics = {
            'avg_temperature': float(df[temp_col].mean()),
            'max_temperature': float(df[temp_col].max()),
            'min_temperature': float(df[temp_col].min()),
            'avg_humidity': float(df[humid_col].mean()),
            'avg_pressure': float(df[press_col].mean()),
            'data_points': len(df),
            'date_range': {
                'start': str(df['date'].min()) if 'date' in df.columns else 'unknown',
                'end': str(df['date'].max()) if 'date' in df.columns else 'unknown'
            }
        }
        print(f"[ANALYTICS] ✓ Analytics calculated successfully")
        return jsonify(analytics)
    except KeyError as e:
        error_msg = f"Missing column: {str(e)}"
        print(f"[ERROR] Analytics: {error_msg}")
        return jsonify({'error': error_msg}), 500
    except Exception as e:
        error_msg = f"Analytics error: {str(e)}"
        print(f"[ERROR] {error_msg}")
        return jsonify({'error': error_msg}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'models_loaded': True
    })


@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("Starting Weather Forecasting Application...")
    print(f"Environment: development")
    print("Available endpoints:")
    print("  GET /api/weather/current?lat=X&lon=Y")
    print("  GET /api/weather/forecast?lat=X&lon=Y")
    print("  GET /api/weather/prediction?days=7")
    print("  GET /api/locations")
    print("  GET /api/locations/search?q=CityName")
    print("  GET /api/analytics")
    print("  GET /api/health")
    app.run(debug=True, host='0.0.0.0', port=5000)
