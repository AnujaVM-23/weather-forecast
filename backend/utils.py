import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class WeatherAnalyzer:
    """Utility class for weather data analysis and processing"""
    
    def __init__(self, data_path: str = '../data/weather_data.csv'):
        """Initialize with weather data"""
        self.df = pd.read_csv(data_path, parse_dates=['date'])
        self.df = self.df.set_index('date')
    
    def get_seasonal_stats(self) -> Dict:
        """Calculate seasonal weather statistics"""
        seasonal_stats = {}
        for season_num, (season_name, months) in enumerate([
            ('Winter', [12, 1, 2]),
            ('Spring', [3, 4, 5]),
            ('Summer', [6, 7, 8]),
            ('Fall', [9, 10, 11])
        ]):
            mask = self.df.index.month.isin(months)
            season_data = self.df[mask]
            seasonal_stats[season_name] = {
                'avg_temp': season_data['temperature'].mean(),
                'max_temp': season_data['temperature'].max(),
                'min_temp': season_data['temperature'].min(),
                'avg_humidity': season_data['humidity'].mean(),
                'avg_pressure': season_data['pressure'].mean()
            }
        return seasonal_stats
    
    def detect_anomalies(self, threshold: float = 2.5) -> List[Dict]:
        """Detect weather anomalies using Z-score"""
        from scipy import stats
        
        anomalies = []
        for column in ['temperature', 'humidity', 'pressure']:
            z_scores = np.abs(stats.zscore(self.df[column].dropna()))
            anomaly_dates = self.df[column].dropna()[z_scores > threshold].index
            
            for date in anomaly_dates:
                anomalies.append({
                    'date': date.isoformat(),
                    'type': column,
                    'value': self.df.loc[date, column],
                    'z_score': z_scores[self.df[column].dropna().index == date].values[0]
                })
        
        return anomalies
    
    def get_weather_extremes(self) -> Dict:
        """Get extreme weather records"""
        return {
            'hottest_day': {
                'date': self.df['temperature'].idxmax().isoformat(),
                'temp': self.df['temperature'].max()
            },
            'coldest_day': {
                'date': self.df['temperature'].idxmin().isoformat(),
                'temp': self.df['temperature'].min()
            },
            'wettest_day': {
                'date': self.df['humidity'].idxmax().isoformat(),
                'humidity': self.df['humidity'].max()
            },
            'driest_day': {
                'date': self.df['humidity'].idxmin().isoformat(),
                'humidity': self.df['humidity'].min()
            },
            'highest_pressure': {
                'date': self.df['pressure'].idxmax().isoformat(),
                'pressure': self.df['pressure'].max()
            },
            'lowest_pressure': {
                'date': self.df['pressure'].idxmin().isoformat(),
                'pressure': self.df['pressure'].min()
            }
        }
    
    def calculate_heat_index(self, temp: float, humidity: float) -> float:
        """Calculate heat index (feels like temperature)"""
        if temp < 26.67:
            return temp
        
        c1 = -42.379
        c2 = 2.04901523
        c3 = 10.14333127
        c4 = -0.22475541
        c5 = -0.00683783
        c6 = -0.05481717
        c7 = 0.00122874
        c8 = 0.00085282
        c9 = -0.00000199
        
        T = temp
        RH = humidity
        
        heat_index = (c1 + c2*T + c3*RH + c4*T*RH + c5*T**2 + 
                     c6*RH**2 + c7*T**2*RH + c8*T*RH**2 + c9*T**2*RH**2)
        
        return round(heat_index, 1)
    
    def get_trend_analysis(self, days: int = 30) -> Dict:
        """Analyze temperature trend over specified days"""
        recent_data = self.df.tail(days)
        
        from scipy import stats
        x = np.arange(len(recent_data))
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, recent_data['temperature'])
        
        return {
            'trend': 'increasing' if slope > 0 else 'decreasing',
            'slope': round(slope, 3),
            'r_squared': round(r_value**2, 3),
            'prediction_next_30_days': round(intercept + slope * (len(recent_data) + 30), 1),
            'volatility': round(recent_data['temperature'].std(), 2)
        }


class LocationManager:
    """Manage location-based weather operations"""
    
    @staticmethod
    def validate_coordinates(lat: float, lon: float) -> Tuple[bool, str]:
        """Validate latitude and longitude"""
        if not -90 <= lat <= 90:
            return False, "Latitude must be between -90 and 90"
        if not -180 <= lon <= 180:
            return False, "Longitude must be between -180 and 180"
        return True, "Valid coordinates"
    
    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates using Haversine formula"""
        from math import radians, cos, sin, asin, sqrt
        
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371  # Earth's radius in kilometers
        
        return round(c * r, 2)


class DataValidator:
    """Validate and clean weather data"""
    
    @staticmethod
    def validate_weather_record(record: Dict) -> Tuple[bool, List[str]]:
        """Validate a weather record for anomalies"""
        errors = []
        
        # Check temperature (-89.2 to 58.8°C is realistic range)
        if not -100 <= record.get('temperature', 0) <= 100:
            errors.append(f"Temperature {record['temperature']} is out of realistic range")
        
        # Check humidity (0-100%)
        if not 0 <= record.get('humidity', 0) <= 100:
            errors.append(f"Humidity {record['humidity']} must be between 0-100%")
        
        # Check pressure (870-1080 hPa is realistic)
        if not 800 <= record.get('pressure', 0) <= 1100:
            errors.append(f"Pressure {record['pressure']} is out of realistic range")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def remove_outliers(df: pd.DataFrame, columns: List[str], threshold: float = 3.0) -> pd.DataFrame:
        """Remove statistical outliers from dataframe"""
        from scipy import stats
        
        df_clean = df.copy()
        
        for column in columns:
            z_scores = np.abs(stats.zscore(df_clean[column]))
            df_clean = df_clean[z_scores < threshold]
        
        return df_clean


class CacheManager:
    """Simple cache management for API responses"""
    
    def __init__(self, cache_dir: str = '../cache', ttl: int = 3600):
        """Initialize cache manager"""
        self.cache_dir = cache_dir
        self.ttl = ttl
        os.makedirs(cache_dir, exist_ok=True)
    
    def get(self, key: str) -> Optional[Dict]:
        """Get cached value if not expired"""
        cache_file = os.path.join(self.cache_dir, f"{key}.json")
        
        if os.path.exists(cache_file):
            file_age = time.time() - os.path.getmtime(cache_file)
            if file_age < self.ttl:
                import json
                with open(cache_file, 'r') as f:
                    return json.load(f)
        
        return None
    
    def set(self, key: str, value: Dict) -> None:
        """Cache a value"""
        import json
        cache_file = os.path.join(self.cache_dir, f"{key}.json")
        
        with open(cache_file, 'w') as f:
            json.dump(value, f)
    
    def clear(self) -> None:
        """Clear all cache"""
        import shutil
        shutil.rmtree(self.cache_dir)
        os.makedirs(self.cache_dir, exist_ok=True)


# Example usage
if __name__ == "__main__":
    import time
    
    print("Weather App Utilities Demo")
    print("=" * 50)
    
    # Weather Analysis
    print("\n[1] Weather Analysis")
    analyzer = WeatherAnalyzer()
    print("\nSeasonal Statistics:")
    seasonal = analyzer.get_seasonal_stats()
    for season, stats in seasonal.items():
        print(f"\n{season}:")
        print(f"  Avg Temperature: {stats['avg_temp']:.1f}°C")
        print(f"  Max Temperature: {stats['max_temp']:.1f}°C")
        print(f"  Humidity: {stats['avg_humidity']:.1f}%")
    
    print("\n\nExtreme Weather Records:")
    extremes = analyzer.get_weather_extremes()
    for key, value in extremes.items():
        print(f"  {key}: {value}")
    
    print("\n\nTrend Analysis (Last 30 days):")
    trend = analyzer.get_trend_analysis(30)
    for key, value in trend.items():
        print(f"  {key}: {value}")
    
    # Location Validation
    print("\n\n[2] Location Validation")
    is_valid, msg = LocationManager.validate_coordinates(40.7128, -74.0060)
    print(f"New York (40.7128, -74.0060): {msg}")
    
    distance = LocationManager.calculate_distance(40.7128, -74.0060, 51.5074, -0.1278)
    print(f"Distance NY to London: {distance} km")
    
    # Data Validation
    print("\n\n[3] Data Validation")
    test_record = {'temperature': 25, 'humidity': 60, 'pressure': 1013}
    is_valid, errors = DataValidator.validate_weather_record(test_record)
    print(f"Record {test_record}: Valid={is_valid}")
    
    print("\n" + "=" * 50)
    print("Demo completed successfully!")
