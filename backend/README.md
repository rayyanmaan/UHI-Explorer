# UHI Explorer Backend

Backend API for the Urban Heat Island Explorer application.

## Setup

1. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up Google Earth Engine authentication:
```bash
earthengine authenticate
```

4. Create `.env` file with your configuration:
```env
GEE_SERVICE_ACCOUNT=uhi-explorer@your-gcp-project.iam.gserviceaccount.com
GEE_PROJECT_ID=MOD11A2
DATABASE_URL=postgresql://user:pass@localhost:5432/uhi_db
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key-here
```

## Running the Server

### Development
```bash
cd backend
python main.py
```

Or with uvicorn:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Analysis
- `POST /api/v1/analysis/create` - Create new analysis
- `GET /api/v1/analysis/{id}` - Get analysis results
- `GET /api/v1/analysis/` - List all analyses
- `GET /api/v1/analysis/{id}/status` - Get analysis status
- `DELETE /api/v1/analysis/{id}` - Delete analysis

### Cities
- `GET /api/v1/cities/search?q=tokyo` - Search for cities
- `GET /api/v1/cities/geocode?city_name=tokyo` - Geocode city
- `GET /api/v1/cities/suggest?q=tok` - Get city suggestions
- `GET /api/v1/cities/popular` - Get popular cities

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── analysis.py
│   │       └── cities.py
│   ├── core/
│   │   ├── config.py
│   │   └── gee_init.py
│   ├── gee/
│   │   ├── lst.py
│   │   ├── ndvi.py
│   │   └── hotspot.py
│   └── schemas/
│       └── analysis.py
├── main.py
└── requirements.txt
```

## Google Earth Engine

This application uses Google Earth Engine for satellite data processing:
- **MODIS/061/MOD11A2**: Land Surface Temperature (1km, 8-day)
- **MODIS/061/MOD13Q1**: NDVI (250m, 16-day)
- **MODIS/061/MCD12Q1**: Land Cover (500m, annual)
- **NASA/VIIRS/002/VNP46A2**: Nighttime Lights (500m, monthly)

## Testing

```bash
pytest
```

## Docker

Build and run with Docker:
```bash
docker build -t uhi-backend .
docker run -p 8000:8000 uhi-backend
```
