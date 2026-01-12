# UHI Explorer - Complete Startup Guide

## 🎯 Project Overview

The UHI Explorer is a comprehensive web application for analyzing Urban Heat Islands using satellite data from Google Earth Engine. The application consists of:

- **Frontend**: Next.js 14 with React, TypeScript, and Tailwind CSS
- **Backend**: FastAPI with Python for Google Earth Engine processing
- **Data Sources**: MODIS satellite imagery for LST, NDVI, Land Cover, and Nighttime Lights

## 📋 Prerequisites

### Required Software
1. **Python 3.9+** - For backend
2. **Node.js 18+** and npm - For frontend
3. **Google Earth Engine Account** - For satellite data access
4. **PostgreSQL** (optional) - For production database
5. **Redis** (optional) - For caching

### Google Earth Engine Setup
Your GEE credentials:
- Email: `maan@uni.minerva.edu`
- Project ID: `MOD11A2`

## 🚀 Quick Start

### Step 1: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv .venv

# On macOS/Linux:
source .venv/bin/activate

# On Windows:
# .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Authenticate with Google Earth Engine
earthengine authenticate
# This will open a browser - log in with maan@uni.minerva.edu

# Test GEE authentication
python -c "import ee; ee.Initialize(project='MOD11A2'); print('✓ GEE Initialized')"
```

### Step 2: Frontend Setup

```bash
# Navigate to frontend directory (from project root)
cd frontend

# Install dependencies (if not already done)
npm install

# Install additional required packages
npm install leaflet react-leaflet recharts axios swr lucide-react
npm install -D @types/leaflet
```

### Step 3: Environment Configuration

#### Backend `.env` file
Create `backend/.env`:
```env
# Google Earth Engine
GEE_SERVICE_ACCOUNT=maan@uni.minerva.edu
GEE_PROJECT_ID=MOD11A2

# API Configuration  
SECRET_KEY=your-secret-key-change-this-in-production

# CORS (update for production)
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Optional: Database (use in-memory by default)
# DATABASE_URL=postgresql://user:pass@localhost:5432/uhi_db
# REDIS_URL=redis://localhost:6379
```

#### Frontend `.env.local` file
Create `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 4: Run the Applications

#### Terminal 1 - Backend
```bash
cd backend
source .venv/bin/activate  # Activate venv
python main.py
```

The backend API will start at: **http://localhost:8000**
- API Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

#### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

The frontend will start at: **http://localhost:3000**

## 🧪 Testing the Application

### 1. Test Backend API

Open http://localhost:8000/docs in your browser. You should see the Swagger UI with available endpoints.

Try these endpoints:
```bash
# Get popular cities
curl http://localhost:8000/api/v1/cities/popular

# Search for a city
curl "http://localhost:8000/api/v1/cities/search?q=tokyo&limit=5"

# Check health
curl http://localhost:8000/health
```

### 2. Create an Analysis

Using the Swagger UI at http://localhost:8000/docs:

1. Navigate to `/api/v1/analysis/create`
2. Click "Try it out"
3. Use this example request:
```json
{
  "city_name": "Tokyo",
  "latitude": 35.6762,
  "longitude": 139.6503,
  "start_year": 2020,
  "end_year": 2023,
  "include_lst": true,
  "include_ndvi": true,
  "include_lulc": true,
  "include_ntl": true,
  "include_hotspots": true
}
```

4. Click "Execute"
5. Copy the `analysis_id` from the response
6. Check status at `/api/v1/analysis/{analysis_id}/status`

### 3. Access the Frontend

1. Open http://localhost:3000
2. You should see the UHI Explorer homepage
3. Try searching for a city
4. Create a new analysis
5. View the results

## 📁 Project Structure

```
uhi/
├── frontend/                 # Next.js frontend application
│   ├── app/                 # App router pages
│   │   ├── page.tsx        # Homepage
│   │   ├── layout.tsx      # Root layout
│   │   └── dashboard/      # Dashboard pages
│   ├── components/         # React components
│   ├── lib/               # Utilities
│   ├── styles/            # Global styles
│   └── public/            # Static assets
│
├── backend/               # FastAPI backend
│   ├── app/
│   │   ├── api/routes/   # API endpoints
│   │   ├── core/         # Configuration
│   │   ├── gee/          # Google Earth Engine modules
│   │   └── schemas/      # Pydantic models
│   └── main.py           # Entry point
│
└── data/                 # Data storage (gitignored)
```

## 🔧 Troubleshooting

### Backend Issues

**Google Earth Engine Authentication Error**
```bash
# Re-authenticate
earthengine authenticate

# Verify initialization
python -c "import ee; ee.Initialize(project='MOD11A2'); print('Success')"
```

**Module Import Errors**
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

**Port Already in Use**
```bash
# Change port in main.py or use different port
uvicorn main:app --port 8001
```

### Frontend Issues

**Module Not Found**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

**API Connection Error**
- Verify backend is running at http://localhost:8000
- Check NEXT_PUBLIC_API_URL in `.env.local`
- Check CORS settings in backend config

**Build Errors**
```bash
# Clear Next.js cache
rm -rf .next
npm run dev
```

## 📊 Understanding the Data

### MODIS Datasets Used

1. **LST (Land Surface Temperature)**
   - Collection: MODIS/061/MOD11A2
   - Resolution: 1km
   - Temporal: 8-day composite
   - Unit: Celsius (converted from Kelvin)

2. **NDVI (Vegetation Index)**
   - Collection: MODIS/061/MOD13Q1
   - Resolution: 250m
   - Temporal: 16-day composite
   - Range: -1 to 1

3. **Land Cover**
   - Collection: MODIS/061/MCD12Q1
   - Resolution: 500m
   - Temporal: Annual
   - Classes: 18 IGBP classes

4. **Nighttime Lights**
   - Collection: NASA/VIIRS/002/VNP46A2
   - Resolution: 500m
   - Temporal: Monthly composite
   - Unit: nW/cm²/sr

## 🎨 Application Features

### Current Features
✅ City search and geocoding
✅ LST analysis with visualization
✅ NDVI analysis with statistics
✅ Multi-year comparison
✅ Background processing
✅ RESTful API with documentation

### Planned Features (Next Steps)
🔲 User authentication
🔲 Interactive map visualizations
🔲 Hotspot detection with spatial statistics
🔲 Mitigation recommendations
🔲 PDF report generation
🔲 Data export (CSV/JSON)
🔲 Real-time processing updates
🔲 Historical analysis comparison

## 📝 Next Steps

1. **Complete Frontend Development**
   - Create dashboard components
   - Add interactive maps (Leaflet)
   - Build charts and visualizations
   - Implement user authentication

2. **Enhance Backend**
   - Add LULC and NTL analyzers
   - Implement spatial statistics (Getis-Ord Gi*)
   - Add database persistence
   - Implement caching with Redis

3. **Deploy Application**
   - Frontend: Vercel
   - Backend: Railway or Google Cloud Run
   - Database: PostgreSQL on Railway

## 🆘 Getting Help

If you encounter issues:

1. Check the terminal output for error messages
2. Verify all environment variables are set
3. Ensure Google Earth Engine authentication is valid
4. Check API documentation at http://localhost:8000/docs
5. Review the error logs in the console

## 📧 Support

For Google Earth Engine issues:
- Documentation: https://developers.google.com/earth-engine
- Python API: https://developers.google.com/earth-engine/guides/python_install

For FastAPI help:
- Documentation: https://fastapi.tiangolo.com

For Next.js help:
- Documentation: https://nextjs.org/docs

---

**Ready to Start?** Run both servers and open http://localhost:3000 in your browser!
