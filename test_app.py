"""
Weather App Test Suite - Verify all components are working
Run this after setup to validate the application
"""

import os
import sys
import json
from pathlib import Path

# Test results tracking
tests_passed = 0
tests_failed = 0

def test_result(test_name, passed, details=""):
    """Print test result"""
    global tests_passed, tests_failed
    
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"  {status}: {test_name}")
    
    if details and not passed:
        print(f"        {details}")
    
    if passed:
        tests_passed += 1
    else:
        tests_failed += 1

def print_header(title):
    """Print section header"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

# ============= TEST SUITE =============

print("\n" + "="*60)
print("  WEATHER FORECASTING APP - TEST SUITE")
print("="*60)

# Test 1: File Structure
print_header("1. FILE STRUCTURE TESTS")

files_to_check = [
    ('backend/app.py', 'Flask application'),
    ('backend/config.py', 'Configuration file'),
    ('backend/train_model.py', 'ML training script'),
    ('backend/generate_data.py', 'Data generation script'),
    ('backend/utils.py', 'Utility functions'),
    ('backend/requirements.txt', 'Python dependencies'),
    ('templates/index.html', 'Dashboard HTML'),
    ('README.md', 'Documentation'),
    ('QUICKSTART.md', 'Quick start guide'),
]

for file_path, description in files_to_check:
    full_path = Path(file_path)
    test_result(
        f"{description} ({file_path})",
        full_path.exists(),
        f"File not found at {full_path}"
    )

# Test 2: Python Dependencies
print_header("2. PYTHON DEPENDENCY TESTS")

required_packages = [
    'Flask', 'requests', 'pandas', 'numpy', 'sklearn',
    'tensorflow', 'matplotlib', 'plotly', 'geopy', 'joblib', 'statsmodels'
]

for package in required_packages:
    try:
        __import__(package)
        test_result(f"{package} installed", True)
    except ImportError:
        test_result(f"{package} installed", False, 
                   f"Install with: pip install {package}")

# Test 3: Data Files
print_header("3. DATA FILE TESTS")

data_dir = Path('data')
test_result("Data directory exists", data_dir.exists())

if data_dir.exists():
    csv_file = data_dir / 'weather_data.csv'
    test_result("weather_data.csv exists", csv_file.exists())
    
    if csv_file.exists():
        try:
            import pandas as pd
            df = pd.read_csv(csv_file)
            test_result("CSV file is valid", True)
            test_result(f"Has {len(df)} records", len(df) > 0)
            test_result("Has date column", 'date' in df.columns)
            test_result("Has temperature column", 'temperature' in df.columns)
            test_result("Has humidity column", 'humidity' in df.columns)
            test_result("Has pressure column", 'pressure' in df.columns)
        except Exception as e:
            test_result("CSV file is valid", False, str(e))

# Test 4: Models
print_header("4. MACHINE LEARNING MODELS TESTS")

models_dir = Path('models')
test_result("Models directory exists", models_dir.exists())

if models_dir.exists():
    models_to_check = [
        ('arima_model.pkl', 'ARIMA model'),
        ('rf_model.pkl', 'Random Forest model'),
        ('scaler_temp.pkl', 'Temperature scaler'),
        ('scaler_humid.pkl', 'Humidity scaler'),
        ('scaler_press.pkl', 'Pressure scaler'),
    ]
    
    for model_file, description in models_to_check:
        model_path = models_dir / model_file
        test_result(f"{description} ({model_file})", model_path.exists())

# Test 5: Flask Application
print_header("5. FLASK APPLICATION TESTS")

try:
    sys.path.insert(0, 'backend')
    from app import app, arima_model, rf_model
    
    test_result("Flask app imports successfully", True)
    test_result("ARIMA model loaded", arima_model is not None)
    test_result("Random Forest model loaded", rf_model is not None)
    
    # Test app routes exist
    with app.app_context():
        routes = ['/api/weather/current', '/api/weather/forecast', 
                 '/api/locations', '/api/analytics', '/api/health']
        
        for route in routes:
            test_result(f"Route {route} registered", 
                       any(str(rule) == route for rule in 
                          [str(r.rule) for r in app.url_map.iter_rules()]))
            
except Exception as e:
    test_result("Flask app imports successfully", False, str(e))

# Test 6: Configuration
print_header("6. CONFIGURATION TESTS")

try:
    sys.path.insert(0, 'backend')
    import config
    
    test_result("API_KEY configured", hasattr(config, 'API_KEY'))
    test_result("BASE_URL configured", hasattr(config, 'BASE_URL'))
    test_result("DEFAULT_LOCATIONS configured", hasattr(config, 'DEFAULT_LOCATIONS'))
    test_result("FLASK_ENV configured", hasattr(config, 'FLASK_ENV'))
    
    if hasattr(config, 'API_KEY'):
        has_key = config.API_KEY != 'your_openweather_api_key_here'
        test_result("API_KEY is set (not placeholder)", has_key,
                   "Run setup and add your OpenWeatherMap API key")
    
    if hasattr(config, 'DEFAULT_LOCATIONS'):
        test_result("Has default locations", len(config.DEFAULT_LOCATIONS) > 0,
                   f"Found {len(config.DEFAULT_LOCATIONS)} locations")

except Exception as e:
    test_result("Configuration loads", False, str(e))

# Test 7: Frontend
print_header("7. FRONTEND TESTS")

try:
    from pathlib import Path
    html_file = Path('templates/index.html')
    
    if html_file.exists():
        with open(html_file, 'r') as f:
            content = f.read()
        
        test_result("HTML file exists", True)
        test_result("Has DOCTYPE", '<!DOCTYPE html>' in content)
        test_result("Has title", '<title>' in content)
        test_result("Has API references", '/api/' in content)
        test_result("Has Plotly.js", 'plotly' in content.lower())
        test_result("Has Font Awesome", 'font-awesome' in content.lower())
    else:
        test_result("HTML file exists", False)

except Exception as e:
    test_result("Frontend tests", False, str(e))

# Test 8: Utils Module
print_header("8. UTILITY FUNCTIONS TESTS")

try:
    sys.path.insert(0, 'backend')
    from utils import WeatherAnalyzer, LocationManager, DataValidator, CacheManager
    
    test_result("WeatherAnalyzer class available", True)
    test_result("LocationManager class available", True)
    test_result("DataValidator class available", True)
    test_result("CacheManager class available", True)
    
    # Test LocationManager
    is_valid, msg = LocationManager.validate_coordinates(40.7128, -74.0060)
    test_result("Coordinate validation works", is_valid)
    
    distance = LocationManager.calculate_distance(40.7128, -74.0060, 51.5074, -0.1278)
    test_result("Distance calculation works", distance > 0,
               f"Distance NY to London: {distance} km")
    
except Exception as e:
    test_result("Utils module tests", False, str(e))

# Test 9: Documentation
print_header("9. DOCUMENTATION TESTS")

docs_to_check = [
    ('README.md', 'Complete documentation'),
    ('QUICKSTART.md', 'Quick start guide'),
]

for doc_file, description in docs_to_check:
    doc_path = Path(doc_file)
    test_result(f"{description} ({doc_file})", doc_path.exists())

# Test 10: Directory Structure
print_header("10. DIRECTORY STRUCTURE TESTS")

dirs_to_check = [
    ('backend', 'Backend directory'),
    ('data', 'Data directory'),
    ('models', 'Models directory'),
    ('templates', 'Templates directory'),
    ('static', 'Static directory'),
]

for dir_name, description in dirs_to_check:
    dir_path = Path(dir_name)
    test_result(f"{description} ({dir_name})", dir_path.is_dir())

# Final Summary
print_header("TEST SUMMARY")

total_tests = tests_passed + tests_failed
pass_rate = (tests_passed / total_tests * 100) if total_tests > 0 else 0

print(f"\n  Total Tests: {total_tests}")
print(f"  Passed: {tests_passed} ✓")
print(f"  Failed: {tests_failed} ✗")
print(f"  Pass Rate: {pass_rate:.1f}%")

if tests_failed == 0:
    print("\n  🎉 ALL TESTS PASSED! Application is ready to use.")
    print("\n  Next steps:")
    print("    1. Make sure you have your OpenWeatherMap API key")
    print("    2. Update config.py with your API key")
    print("    3. Run: python backend/app.py")
    print("    4. Open: http://localhost:5000")
else:
    print(f"\n  ⚠️  {tests_failed} test(s) failed. Please review above.")
    print("  Common issues:")
    print("    - Missing dependencies: pip install -r backend/requirements.txt")
    print("    - Missing API key: Edit backend/config.py")
    print("    - Missing models: python backend/train_model.py")
    print("    - Missing data: python backend/generate_data.py")

print("\n" + "="*60 + "\n")

sys.exit(0 if tests_failed == 0 else 1)
