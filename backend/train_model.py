import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
from statsmodels.tsa.arima.model import ARIMA
import numpy as np
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

# Create models directory if it doesn't exist
os.makedirs('../models', exist_ok=True)

# Load data
df = pd.read_csv('../data/weather_data.csv', parse_dates=['date'])
df = df.set_index('date')

# Prepare features for machine learning model
df['temp_rolling_mean'] = df['temperature'].rolling(window=7).mean()
df['humidity_rolling_mean'] = df['humidity'].rolling(window=7).mean()
df['pressure_rolling_mean'] = df['pressure'].rolling(window=7).mean()
df['temp_lag_1'] = df['temperature'].shift(1)
df['temp_lag_7'] = df['temperature'].shift(7)
df.dropna(inplace=True)

# Normalize data
scaler_temp = MinMaxScaler()
scaler_humid = MinMaxScaler()
scaler_press = MinMaxScaler()

df['temp_normalized'] = scaler_temp.fit_transform(df[['temperature']])
df['humid_normalized'] = scaler_humid.fit_transform(df[['humidity']])
df['press_normalized'] = scaler_press.fit_transform(df[['pressure']])

# Train ARIMA model for temperature
print("Training ARIMA model...")
data = df['temperature'].values
arima_model = ARIMA(data, order=(5, 1, 0))
arima_fit = arima_model.fit()

# Train Random Forest for advanced prediction
print("Training Random Forest model...")
X = df[['temp_rolling_mean', 'humidity_rolling_mean', 'pressure_rolling_mean', 'temp_lag_1', 'temp_lag_7']]
y = df['temperature']

rf_model = RandomForestRegressor(n_estimators=100, max_depth=20, random_state=42, n_jobs=-1)
rf_model.fit(X, y)

# Save models
joblib.dump(arima_fit, '../models/arima_model.pkl')
joblib.dump(rf_model, '../models/rf_model.pkl')
joblib.dump(scaler_temp, '../models/scaler_temp.pkl')
joblib.dump(scaler_humid, '../models/scaler_humid.pkl')
joblib.dump(scaler_press, '../models/scaler_press.pkl')

print("Models trained and saved successfully!")
print(f"ARIMA Model Summary:\n{arima_fit.summary()}")
print(f"Random Forest Model - Feature Importance:\n{pd.DataFrame({'feature': X.columns, 'importance': rf_model.feature_importances_}).sort_values('importance', ascending=False)}")