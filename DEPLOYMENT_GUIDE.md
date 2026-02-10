# DEPLOYMENT & CONFIGURATION GUIDE

## 🔧 Initial Setup

### 1. Get Your OpenWeatherMap API Key

**Free Plan Benefits:**
- 1,000 API calls/day
- Current weather, 5-day forecast
- No credit card required

**Steps:**
1. Go to: https://openweathermap.org/api
2. Click "Sign Up" or "Log In"
3. Navigate to API keys section
4. Copy your default API key
5. Edit `backend/config.py`:
```python
API_KEY = 'your_copied_api_key_here'
```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Generate Data & Train Models

```bash
# Terminal 1: Generate 3 years of synthetic weather data
python generate_data.py

# Terminal 2: Train ARIMA and Random Forest models
python train_model.py
```

Expected output:
```
✓ Models trained and saved successfully!
✓ Historical data loaded successfully
✓ Models loaded successfully
```

### 4. Start Application

```bash
python app.py
```

Expected output:
```
Starting Weather Forecasting Application...
Environment: development
Available endpoints:
  GET /api/weather/current?lat=X&lon=Y
  GET /api/weather/forecast?lat=X&lon=Y
  ...
 * Running on http://127.0.0.1:5000
```

---

## 🌐 URL Access

- **Local Dashboard**: http://localhost:5000
- **API Health Check**: http://localhost:5000/api/health

---

## ☁️ CLOUD DEPLOYMENT

### Option 1: Heroku (Easiest - PaaS)

**Prerequisites:**
- Heroku account (free tier available)
- Heroku CLI installed

**Steps:**

```bash
# 1. Login to Heroku
heroku login

# 2. Create new Heroku app
heroku create your-app-name

# 3. Add Procfile to project root
echo "web: cd backend && python app.py" > Procfile

# 4. Set API key as environment variable
heroku config:set API_KEY="your_actual_key"

# 5. Set production mode
heroku config:set FLASK_ENV=production

# 6. Deploy
git push heroku main

# 7. View logs
heroku logs --tail
```

**Heroku app will be at:** `https://your-app-name.herokuapp.com`

### Option 2: AWS EC2 (Flexible - IaaS)

**Prerequisites:**
- AWS account
- EC2 instance (Ubuntu 20.04)
- SSH access configured

**Steps:**

```bash
# 1. SSH into instance
ssh -i key.pem ubuntu@your-instance-ip

# 2. Update system
sudo apt update && sudo apt upgrade -y

# 3. Install Python and pip
sudo apt install -y python3-pip python3-venv

# 4. Clone your repo
git clone your-repo-url
cd weatherapp

# 5. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 6. Install dependencies
pip install -r backend/requirements.txt

# 7. Set API key
export API_KEY="your_actual_key"

# 8. Run with Gunicorn (production server)
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app

# 9. Use systemd for auto-start
sudo nano /etc/systemd/system/weather-app.service
```

**Systemd service file:**
```ini
[Unit]
Description=Weather Forecasting App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/weatherapp
Environment="API_KEY=your_key"
ExecStart=/home/ubuntu/weatherapp/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable weather-app
sudo systemctl start weather-app
sudo systemctl status weather-app
```

### Option 3: Docker (Containerized)

**Prerequisites:**
- Docker installed

**Dockerfile:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Copy requirements
COPY backend/requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Generate data
RUN python backend/generate_data.py

# Train models
RUN python backend/train_model.py

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_ENV=production
ENV API_KEY=${API_KEY}

# Run app
CMD ["python", "backend/app.py"]
```

**Build and run:**
```bash
# Build image
docker build -t weather-app .

# Run container
docker run -e API_KEY="your_key" -p 5000:5000 weather-app

# Or use Docker Compose
docker-compose up
```

### Option 4: Google Cloud Run (Serverless)

**Prerequisites:**
- Google Cloud account
- Google Cloud CLI installed

**Steps:**
```bash
# 1. Create requirements.txt with gcloud info
# 2. Create main.py wrapper for Cloud Run
# 3. Deploy
gcloud run deploy weather-app \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars API_KEY=your_key
```

---

## 🔐 SECURITY BEST PRACTICES

### 1. API Key Management

**Never commit API keys:**
```bash
# Use .env file (add to .gitignore)
echo "API_KEY=your_actual_key" > .env

# Load in Python
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv('API_KEY')
```

**.gitignore:**
```
.env
.env.local
*.pkl
models/
cache/
__pycache__/
.DS_Store
```

### 2. Environment Variables

**Development:**
```python
# config.py
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('API_KEY', 'development_key')
FLASK_ENV = 'development'
DEBUG = True
```

**Production:**
```python
API_KEY = os.getenv('API_KEY')  # Must be set!
FLASK_ENV = 'production'
DEBUG = False
SECRET_KEY = os.getenv('SECRET_KEY')
```

### 3. HTTPS Only

```python
# In app.py
from flask_talisman import Talisman
Talisman(app, force_https=True)
```

### 4. Rate Limiting

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/weather/current')
@limiter.limit("10 per minute")
def get_current_weather():
    ...
```

### 5. CORS Configuration

```python
from flask_cors import CORS

CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"],
        "methods": ["GET", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})
```

---

## 📊 MONITORING & LOGGING

### 1. Application Logging

```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    file_handler = RotatingFileHandler('logs/app.log', 
                                      maxBytes=10240000, 
                                      backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Weather app startup')
```

### 2. Error Tracking

Use Sentry for error tracking:
```bash
pip install sentry-sdk[flask]
```

```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

### 3. Performance Monitoring

```python
import time
from functools import wraps

def measure_time(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start = time.time()
        result = f(*args, **kwargs)
        end = time.time()
        app.logger.info(f"{f.__name__} took {end-start:.3f}s")
        return result
    return decorated_function

@app.route('/api/weather/current')
@measure_time
def get_current_weather():
    ...
```

---

## 📈 SCALING CONSIDERATIONS

### 1. Database

Replace CSV with database:
```bash
pip install Flask-SQLAlchemy psycopg2-binary
```

### 2. Caching

Add Redis for caching:
```bash
pip install redis
```

```python
from redis import Redis
cache = Redis(host='localhost', port=6379)

@app.route('/api/weather/current')
def get_current_weather():
    cache_key = f"weather_{lat}_{lon}"
    cached = cache.get(cache_key)
    if cached:
        return json.loads(cached)
    # ... fetch and cache ...
```

### 3. Load Balancing

Use Nginx or HAProxy:
```nginx
upstream weather_app {
    server localhost:5000;
    server localhost:5001;
    server localhost:5002;
}

server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://weather_app;
    }
}
```

---

## 🧪 TESTING DEPLOYMENT

### Local Testing
```bash
# Test with production settings
python -c "
import sys
sys.path.insert(0, 'backend')
from app import app
with app.test_client() as client:
    response = client.get('/api/health')
    print(response.json)
"
```

### API Testing Tools
- **Postman**: Import API collection
- **curl**: Command line testing
- **Python requests**: Programmatic testing

```bash
# Test current weather endpoint
curl "http://localhost:5000/api/weather/current?lat=40.7128&lon=-74.0060"

# Test search endpoint
curl "http://localhost:5000/api/locations/search?q=London"
```

---

## 🚨 TROUBLESHOOTING DEPLOYMENT

### Issue: "ModuleNotFoundError"
```bash
# Install missing package
pip install package-name

# Freeze requirements
pip freeze > requirements.txt
```

### Issue: "API Key invalid"
- Verify key from openweathermap.org
- Check key is correctly set in config/env
- Ensure key hasn't been revoked

### Issue: "Port already in use"
```bash
# Find process using port 5000
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or use different port
python backend/app.py --port 5001
```

### Issue: "Out of memory"
- Reduce batch size in model training
- Clear cache regularly
- Use database instead of CSV

### Issue: "Slow performance"
- Enable caching (Redis)
- Add database indexes
- Use CDN for static files
- Implement rate limiting

---

## 📋 DEPLOYMENT CHECKLIST

Before deploying to production:

- [ ] API key configured and validated
- [ ] All dependencies installed
- [ ] Data generated and models trained
- [ ] Tests passing (run test_app.py)
- [ ] Environment variables set
- [ ] HTTPS/SSL configured
- [ ] Logging enabled
- [ ] Error handling tested
- [ ] Rate limiting configured
- [ ] CORS properly configured
- [ ] Security headers set
- [ ] Database backed up
- [ ] Models backed up
- [ ] Monitoring/alerts enabled
- [ ] Documentation updated

---

## 📚 USEFUL COMMANDS

```bash
# Development
python backend/app.py

# Production (with Gunicorn)
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app

# Testing
python test_app.py

# Data generation
python backend/generate_data.py

# Model training
python backend/train_model.py

# Database
python backend/manage.py db upgrade

# View logs
tail -f logs/app.log

# API testing
curl http://localhost:5000/api/health
```

---

## 🎯 PRODUCTION ENVIRONMENT

**Recommended:**
- Server: Linux (Ubuntu 20.04+)
- Python: 3.8+
- Database: PostgreSQL
- Cache: Redis
- Reverse Proxy: Nginx
- Process Manager: Systemd or Supervisor
- SSL: Let's Encrypt

**Monitoring Stack:**
- Datadog or New Relic
- ELK Stack for logging
- Grafana for visualization
- PagerDuty for alerts

---

**Last Updated:** February 2, 2026
**Version:** 1.0.0
