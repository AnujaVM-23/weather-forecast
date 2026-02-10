import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

# Create data directory if it doesn't exist
os.makedirs('../data', exist_ok=True)

# Generate sample historical weather data
start_date = datetime(2020, 1, 1)
dates = [start_date + timedelta(days=i) for i in range(365*3)]  # 3 years

np.random.seed(42)
temp = 20 + 10 * np.sin(2 * np.pi * np.arange(len(dates)) / 365) + np.random.normal(0, 2, len(dates))
humidity = 50 + 20 * np.random.normal(0, 1, len(dates))
pressure = 1013 + np.random.normal(0, 10, len(dates))

df = pd.DataFrame({
    'date': dates,
    'temperature': temp,
    'humidity': humidity,
    'pressure': pressure
})

df.to_csv('../data/weather_data.csv', index=False)
print("✓ Data generated successfully: ../data/weather_data.csv")