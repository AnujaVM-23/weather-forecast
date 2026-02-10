# Configuration file
API_KEY = 'your_openweather_api_key_here'  # Replace with actual API key from https://openweathermap.org/api
BASE_URL = 'http://api.openweathermap.org/data/2.5/'
FORECAST_URL = 'http://api.openweathermap.org/data/2.5/forecast'

# Flask configuration
FLASK_ENV = 'development'
DEBUG = True
SECRET_KEY = 'your_secret_key_here'

# Database/Data paths
DATA_PATH = '../data/weather_data.csv'
MODELS_PATH = '../models/'

# Prediction parameters
FORECAST_DAYS = 7
FORECAST_HOURS = 24

# Default locations for testing
DEFAULT_LOCATIONS = [
    {'name': 'New York', 'lat': 40.7128, 'lon': -74.0060},
    {'name': 'London', 'lat': 51.5074, 'lon': -0.1278},
    {'name': 'Tokyo', 'lat': 35.6762, 'lon': 139.6503},
    {'name': 'Sydney', 'lat': -33.8688, 'lon': 151.2093}
]