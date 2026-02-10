import requests
import json

API_KEY = '9230dbca975e878f98f35c74748ab421'
BASE_URL = 'http://api.openweathermap.org/data/2.5/'

print("=" * 60)
print("TESTING OPENWEATHERMAP API")
print("=" * 60)

# Test 1: Current Weather
print("\n[TEST 1] Testing Current Weather API...")
try:
    url = f"{BASE_URL}weather"
    params = {
        'lat': 51.5074,
        'lon': -0.1278,
        'appid': API_KEY,
        'units': 'metric'
    }
    response = requests.get(url, params=params, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    if response.status_code == 200:
        data = response.json()
        print(f"✓ SUCCESS! Got weather for {data.get('name')}")
        print(f"  Temperature: {data['main']['temp']}°C")
    else:
        print(f"✗ FAILED! Error: {response.text}")
except Exception as e:
    print(f"✗ EXCEPTION: {str(e)}")

# Test 2: One Call API (Forecast)
print("\n[TEST 2] Testing One Call API (Forecast)...")
try:
    url = 'http://api.openweathermap.org/data/2.5/onecall'
    params = {
        'lat': 51.5074,
        'lon': -0.1278,
        'appid': API_KEY,
        'units': 'metric'
    }
    response = requests.get(url, params=params, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    if response.status_code == 200:
        print(f"✓ SUCCESS! Got forecast data")
    else:
        print(f"✗ FAILED! Error: {response.text}")
except Exception as e:
    print(f"✗ EXCEPTION: {str(e)}")

# Test 3: Location Search
print("\n[TEST 3] Testing Location Search (Geocoding)...")
try:
    url = 'http://api.openweathermap.org/geo/1.0/direct'
    params = {
        'q': 'London',
        'appid': API_KEY,
        'limit': 1
    }
    response = requests.get(url, params=params, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    if response.status_code == 200:
        data = response.json()
        if data:
            print(f"✓ SUCCESS! Found location")
            print(f"  Name: {data[0].get('name')}, Country: {data[0].get('country')}")
        else:
            print(f"✗ No locations found")
    else:
        print(f"✗ FAILED! Error: {response.text}")
except Exception as e:
    print(f"✗ EXCEPTION: {str(e)}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
